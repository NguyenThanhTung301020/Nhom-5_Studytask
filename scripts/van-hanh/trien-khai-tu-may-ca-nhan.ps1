<#
  Triển khai mã đang có trên MÁY CÁ NHÂN lên máy chủ, không cần chờ gộp PR.
  Dùng khi cần đưa bản của nhánh hiện tại lên máy chủ ngay; sau khi PR được gộp, so hash lại với master.
  Cách dùng (PowerShell, tại thư mục gốc repo, đã commit hết thay đổi):
      .\scripts\van-hanh\trien-khai-tu-may-ca-nhan.ps1
  Việc script làm:
    1. Từ chối chạy nếu còn thay đổi chưa commit (để bản trên máy chủ luôn tương ứng một commit cụ thể).
    2. Dựng giao diện trên máy này (`npm ci`, `npm run build`), đóng gói server/, deploy/ (`git archive HEAD`)
       cùng dist/ -> scp lên máy chủ. Máy chủ không cần cài Node.
    3. Giải nén vào ~/studytask-deploy, chạy `sudo bash deploy/deploy.sh --prebuilt` (hỏi mật khẩu sudo).
    4. So SHA256 tệp đang chạy với tệp vừa giải nén (ngay trên máy chủ), ghi một dòng vào ~/deploy-log.txt.
#>
param([string]$Server = 'studytask@192.168.2.187')
$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path "$PSScriptRoot\..\..").Path
Set-Location $repo

if (git status --porcelain) { throw 'Còn thay đổi chưa commit. Hãy commit (và nên push) trước khi triển khai.' }
$commit = (git rev-parse --short HEAD).Trim()
$branch = (git branch --show-current).Trim()
Write-Host "Triển khai commit $commit (nhánh $branch) lên $Server" -ForegroundColor Cyan

npm ci --no-audit --no-fund
if ($LASTEXITCODE) { throw 'npm ci thất bại.' }
npm run build
if ($LASTEXITCODE) { throw 'Dựng giao diện thất bại; chưa gửi gì lên máy chủ.' }

$stage = Join-Path $env:TEMP "studytask-deploy-$commit"
if (Test-Path $stage) { Remove-Item -Recurse -Force $stage }
New-Item -ItemType Directory -Force $stage | Out-Null
git archive --format=tar -o "$stage.tar" HEAD server deploy
if ($LASTEXITCODE) { throw 'git archive thất bại.' }
tar -xf "$stage.tar" -C $stage
if ($LASTEXITCODE) { throw 'Giải nén gói tạm thất bại.' }
Copy-Item -Recurse (Join-Path $repo 'dist') (Join-Path $stage 'dist')
# Windows PowerShell 5.1 làm rơi dấu ngoặc kép khi truyền chuỗi lệnh cho ssh, nên không gửi lệnh nhiều dòng
# qua tham số: ghi thành tệp .sh (UTF-8 không BOM, xuống dòng LF), đóng gói cùng bản dựng rồi chỉ gọi tên tệp.
function Write-ShellFile([string]$Name, [string]$Text) {
  [IO.File]::WriteAllText((Join-Path $stage $Name), ($Text -replace "`r", '') + "`n", (New-Object Text.UTF8Encoding $false))
}

$install = @'
set -e
cd ~/studytask-deploy
find server deploy -type f \( -name '*.py' -o -name '*.js' -o -name '*.sh' -o -name '*.conf' -o -name '*.html' -o -name '*.css' -o -name '*.service' -o -name '*.timer' \) -exec sed -i 's/\r$//' {} +
sudo bash deploy/deploy.sh --prebuilt
echo "$(date -u '+%Y-%m-%d %H:%M:%S') UTC | commit __COMMIT__ | nhanh __BRANCH__ | tu may ca nhan" >> ~/deploy-log.txt
'@
Write-ShellFile 'cai-dat.sh' $install.Replace('__COMMIT__', $commit).Replace('__BRANCH__', $branch)

$check = @'
cd ~/studytask-deploy; bad=0
cmp_one() {
  a=$(sha256sum "$1" | cut -d' ' -f1); b=$(sha256sum "$2" 2>/dev/null | cut -d' ' -f1)
  if [ "$a" = "$b" ]; then echo "KHOP  $2  ${a:0:16}"; else echo "LECH  $2"; bad=1; fi
}
cmp_one server/studytask_api.py /opt/studytask/studytask_api.py
for f in $(cd dist && find . -type f | sed 's|^\./||' | sort); do cmp_one "dist/$f" "/var/www/studytask/$f"; done
# Từng dịch vụ phải `active`; một dịch vụ không chạy là lỗi (trước đây `is-active | tr` luôn trả về 0 nên bị bỏ qua)
for s in studytask-api nginx cloudflared; do
  st=$(systemctl is-active "$s" 2>&1); echo "DICH VU  $s: $st"
  [ "$st" = active ] || bad=1
done
# API phải trả lời (đợi tối đa 20 giây sau khi khởi động lại, vì lần đầu có thể di trú dữ liệu)
ready=0
for i in $(seq 1 40); do
  if curl -fsS -m3 -o /dev/null http://127.0.0.1:8787/api/auth/me 2>/dev/null; then ready=1; break; fi
  sleep 0.5
done
if [ "$ready" = 1 ]; then echo "API      san sang (GET /api/auth/me = 200)"; else echo "API      KHONG TRA LOI sau 20 giay"; bad=1; fi
code=$(curl -s -m5 -o /dev/null -w '%{http_code}' http://127.0.0.1/ || true)
if [ "$code" = 200 ]; then echo "NGINX    trang chu = 200"; else echo "NGINX    trang chu = ${code:-khong ket noi} (mong doi 200)"; bad=1; fi
echo "$(date -u '+%Y-%m-%d %H:%M:%S') UTC | commit __COMMIT__ | xac nhan sau trien khai: $([ "$bad" = 0 ] && echo DAT || echo LOI)" >> ~/deploy-log.txt
tail -2 ~/deploy-log.txt
exit $bad
'@
Write-ShellFile 'kiem-tra.sh' $check.Replace('__COMMIT__', $commit)

$tmp = Join-Path $env:TEMP "studytask-deploy-$commit.tar.gz"
tar -czf $tmp -C $stage server deploy dist cai-dat.sh kiem-tra.sh
if ($LASTEXITCODE) { throw 'Đóng gói thất bại.' }

scp $tmp "${Server}:~/studytask-deploy.tar.gz"
if ($LASTEXITCODE) { throw 'scp thất bại: kiểm tra mạng LAN và khóa SSH.' }

ssh $Server 'rm -rf ~/studytask-deploy && mkdir ~/studytask-deploy && tar -xzf ~/studytask-deploy.tar.gz -C ~/studytask-deploy && rm ~/studytask-deploy.tar.gz'
if ($LASTEXITCODE) { throw 'Giải nén trên máy chủ thất bại; chưa cài gì.' }

ssh -t $Server 'bash ~/studytask-deploy/cai-dat.sh'
if ($LASTEXITCODE) { throw 'Triển khai trên máy chủ thất bại, xem thông báo ở trên (nginx -t lỗi thì nginx vẫn chạy cấu hình cũ).' }

Write-Host 'So hash tệp đang chạy với tệp vừa giải nén (so trên máy chủ, không lệch CRLF)...' -ForegroundColor Cyan
ssh $Server 'bash ~/studytask-deploy/kiem-tra.sh'
if ($LASTEXITCODE) { throw 'KHÔNG ĐẠT: có tệp lệch, dịch vụ không chạy hoặc API/nginx không trả lời. Xem kết quả ở trên; đừng coi là đã triển khai thành công.' }
Write-Host 'Xong: dịch vụ chạy, API sẵn sàng và tệp trên máy chủ khớp commit đã đóng gói.' -ForegroundColor Green
