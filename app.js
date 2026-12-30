// app.js – StudyTask v3.0 – Root component
import { SAMPLE_SUBJECTS, SAMPLE_DEADLINES, SAMPLE_HOMEWORKS, SAMPLE_QUIZZES, SAMPLE_MATERIALS,
         SAMPLE_SCHEDULE, SAMPLE_EXAMS, SAMPLE_NEWS, SAMPLE_FORMS,
         DEFAULT_PROFILE, DEFAULT_TEACHER_PROFILE, DEFAULT_ADMIN_PROFILE, BLANK_STUDENT_PROFILE,
         DEFAULT_LIBRARY, DEFAULT_SETTINGS, DEMO_ACCOUNTS, SAMPLE_ACTIVITY, NAV_ITEMS } from './utils/constants.js'
import { load, save, applySettings, getDaysUntil } from './utils/helpers.js'
import { scopeSubjects, scopeBySubject, scopeByClass, DISPLAY_YEARS_DEFAULT, clampDisplayYears } from './utils/scope.js'
import { scheduleText } from './utils/roleText.js'
import { getDocument, hasOwnThesis } from './utils/store.js'
import { DEFAULT_FINANCE_CONFIG, tuitionSummary, tuitionReminder } from './utils/tuition.js'
import { initFirebase, isFirebaseReady, onAuth, checkAuth, fbLogout,
         loadSharedData, saveSharedKey,
         loadUserData, saveUserKey,
         getUserProfile, setUserProfile, fetchAllUsers,
         logActivity, loadAllActivities, loadMyQuizResults, loadAllQuizResults,
         cancelHomeworkSubmission, pruneHomeworkFiles } from './utils/firebase.js'
import { loadOfficialActivities } from './utils/quizScores.js'
import { echoGuard, recoverFromSaveError, refreshShared } from './utils/sharedSync.js'
import { postScopes } from './utils/notices.js'
import { sessionUser } from './utils/sessionUser.js'
import { createUserList, dropOldUserCache } from './utils/userDirectory.js'

import { lazyPage } from './utils/lazyPage.js'
import Login          from './components/Login.js'
import LoadError      from './components/LoadError.js'
import Navbar         from './components/Navbar.js'
import ChatNotifier   from './components/ChatNotifier.jsx'
import { startRealtime, stopRealtime, subscribe as subscribeChat, chatStatus, chatBoxes, chatThreads, desktopNotify, beep } from './utils/chat.js'
import { chatNotifications, mergeNotifications, countUnread, markSeen, tabTitle } from './utils/notifications.js'
import { ownBox } from './utils/contact.js'
import { dueReminders, reminderMessage, pruneSent, showSystemNotification, CHECK_EVERY_MS } from './utils/pwa.js'
import Sidebar        from './components/Sidebar.jsx'
import SettingsDrawer from './components/SettingsDrawer.js'

import { openContact } from './components/ContactButton.js'
import QuickNote  from './components/QuickNote.js'
import { ownerOf, adoptLegacy, NOTE_KEY } from './utils/quickNote.js'

const { useState, useEffect, useRef, useCallback, useMemo, Suspense, createElement: h } = window.React

// Mỗi trang là một tệp riêng, tải khi mở; sau khi đăng nhập thì tải trước lúc rảnh.
const Dashboard     = lazyPage(() => import('./pages/Dashboard.js'))
const Subjects      = lazyPage(() => import('./pages/Subjects.js'))
const Deadlines     = lazyPage(() => import('./pages/Deadlines.js'))
const Statistics    = lazyPage(() => import('./pages/Statistics.js'))
const Library       = lazyPage(() => import('./pages/Library.jsx'))
const Contact       = lazyPage(() => import('./pages/Contact.js'))
const Profile       = lazyPage(() => import('./pages/Profile.js'))
const Admin         = lazyPage(() => import('./pages/Admin.js'))
const Quiz          = lazyPage(() => import('./pages/Quiz.js'))
const Tools         = lazyPage(() => import('./pages/Tools.js'))
const Reports       = lazyPage(() => import('./pages/Reports.js'))
const Schedule      = lazyPage(() => import('./pages/Schedule.js'))
const News          = lazyPage(() => import('./pages/News.js'))
const Forms         = lazyPage(() => import('./pages/Forms.js'))
const Directory     = lazyPage(() => import('./pages/Directory.js'))
const MonthCalendar = lazyPage(() => import('./pages/MonthCalendar.js'))
const Tuition       = lazyPage(() => import('./pages/Tuition.js'))
const GradingPolicy = lazyPage(() => import('./pages/GradingPolicy.js'))
const Curriculum    = lazyPage(() => import('./pages/Curriculum.js'))
const Graduation    = lazyPage(() => import('./pages/Graduation.js'))
const Transcript    = lazyPage(() => import('./pages/Transcript.js'))
const Theses        = lazyPage(() => import('./pages/Theses.js'))
const PAGE_LIST = [Dashboard, Subjects, Deadlines, Statistics, Library, Contact, Profile, Admin, Quiz, Tools, Reports, Schedule, News, Forms, Directory, MonthCalendar, Tuition, GradingPolicy, Curriculum, Graduation, Transcript, Theses]

const FIREBASE_OK = initFirebase()
dropOldUserCache(localStorage)   // bản trước lưu danh sách tài khoản trong trình duyệt
// Các trang cần danh sách tài khoản (nhân viên): báo khi đang tải hoặc tải lỗi, thay vì để trang trông như không có dữ liệu
const USER_LIST_PAGES = ['dashboard', 'directory', 'reports', 'admin', 'tuition', 'curriculum']

// V6: khi có Firebase (production hoặc Emulator) KHÔNG dùng dữ liệu mẫu làm giá trị mặc định và không ghi nó lên Firestore.
// Dữ liệu mẫu chỉ còn ở chế độ cục bộ (?offline=1) và được nạp vào Emulator bằng `npm run seed`.
const SEED = FIREBASE_OK
  ? { subjects: [], deadlines: [], homeworks: [], quizzes: [], materials: [], schedule: [], exams: [], news: [], forms: [], library: [] }
  : { subjects: SAMPLE_SUBJECTS, deadlines: SAMPLE_DEADLINES, homeworks: SAMPLE_HOMEWORKS, quizzes: SAMPLE_QUIZZES,
      materials: SAMPLE_MATERIALS, schedule: SAMPLE_SCHEDULE, exams: SAMPLE_EXAMS, news: SAMPLE_NEWS, forms: SAMPLE_FORMS, library: DEFAULT_LIBRARY }

function App() {
  const [user,         setUser]         = useState(null)
  const [allUsers,     setAllUsers]     = useState([])   // nhân viên: mọi tài khoản; sinh viên: mình và giáo viên dạy mình (máy chủ lọc, xem user_list)
  const [usersStatus,  setUsersStatus]  = useState('idle')   // idle | loading | ready | error
  const userList = useRef(null)
  if (!userList.current) userList.current = createUserList({ fetchUsers: fetchAllUsers, onChange: ({ status, users }) => {
    setUsersStatus(status)
    if (users) setAllUsers(users)
  } })
  const [authChecked,  setAuthChecked]  = useState(!FIREBASE_OK)
  const [page,         setPage]         = useState('dashboard')
  const [subjects,     setSubjects]     = useState(SEED.subjects)
  const [deadlines,    setDeadlines]    = useState(SEED.deadlines)
  const [homeworks,    setHomeworks]    = useState(SEED.homeworks)   // ĐỊNH NGHĨA bài tập (dùng chung)
  const [homeworkSubs, setHomeworkSubs] = useState({})                 // trạng thái/nộp bài theo từng SV (cá nhân)
  const [quizzes,      setQuizzes]      = useState(SEED.quizzes)
  const [materials,    setMaterials]    = useState(SEED.materials) // tài liệu học phần
  const [schedule,     setSchedule]     = useState(SEED.schedule)  // thời khóa biểu (dùng chung)
  const [exams,        setExams]        = useState(SEED.exams)     // lịch thi (dùng chung)
  const [news,         setNews]         = useState(SEED.news)      // tin tức (dùng chung)
  const [forms,        setForms]        = useState(SEED.forms)     // biểu mẫu (dùng chung)
  const [submissions,  setSubmissions]  = useState([])          // kết quả làm bài của student
  const [profile,      setProfile]      = useState(FIREBASE_OK ? BLANK_STUDENT_PROFILE : DEFAULT_PROFILE)
  const [library,      setLibrary]      = useState(SEED.library)
  const [contacts,     setContacts]     = useState([])
  const [settings,     setSettings]     = useState(() => load('st_settings', DEFAULT_SETTINGS))
  const [showSettings, setShowSettings] = useState(false)
  const [sidebarOpen,  setSidebarOpen]  = useState(false)   // mở sidebar trên mobile
  const [notifSeen,    setNotifSeen]    = useState(() => load('st_notif_seen', []))
  const [dlFilter,     setDlFilter]     = useState({})
  const [syncError,    setSyncError]    = useState(null)   // câu báo lỗi khi máy chủ không nhận một lần lưu dữ liệu chung (L1)

  const [loadError,    setLoadError]    = useState(null)   // { message } khi chưa đọc được phiên, tài khoản hoặc dữ liệu: hiện màn hình báo lỗi thay cho trang
  const [retrying,     setRetrying]     = useState(false)

  // Flag ngăn useEffect ghi Firestore trước khi load xong; đọc lỗi thì giữ false nên không có lệnh ghi nào
  const dataReady = useRef(false)
  // Bản cuối đã đọc/đã gửi của từng khóa, để useEffect lưu không gửi ngược dữ liệu vừa đọc (utils/sharedSync.js)
  const echo = useRef(null)
  if (!echo.current) echo.current = echoGuard()

  // ── Tải dữ liệu (Firestore → localStorage → mặc định) ─────────
  // sharedData/global : subjects, deadlines, quizzes, materials  (dùng chung)
  // userData/{uid}    : profile, homeworks, submissions, library  (cá nhân)
  const loadAppData = useCallback(async (uid, fbUser, stillCurrent = () => true) => {
    dataReady.current = false
    setSyncError(null)

    // null = máy chủ trả lời là chưa có dữ liệu. Đọc lỗi thì ném ra cho nơi gọi, không đi tiếp: trước đây một lần 502 bị coi là
    // "chưa có dữ liệu", trang ghi giá trị mặc định đè lên dữ liệu thật (biên bản 45).
    const [shared, personal] = isFirebaseReady()
      ? await Promise.all([loadSharedData(), uid ? loadUserData(uid) : null])
      : [null, null]
    if (!stillCurrent()) return   // trong lúc chờ đã đăng xuất hoặc đổi tài khoản

    const ss = shared   || {}
    const ps = personal || {}

    // Dữ liệu cá nhân trong localStorage chỉ dùng lại khi nó thuộc ĐÚNG tài khoản đang đăng nhập.
    // (Lỗi cũ: tài khoản B đăng nhập sau tài khoản A trên cùng máy sẽ nhận hồ sơ của A
    //  từ st_profile và bản đó còn bị ghi ngược lên Firestore của B.)
    const ownerKey  = uid || fbUser?.username || fbUser?.email || 'guest'
    const prevOwner = load('st_owner', null)
    const sameOwner = prevOwner === ownerKey
    // Ghi chú nhanh và kế hoạch ôn thi nay lưu riêng từng tài khoản; dữ liệu bản trước chuyển cho người dùng máy gần nhất
    ;[NOTE_KEY, 'st_studyplan'].forEach(k => adoptLegacy(localStorage, k, prevOwner, ownerKey))
    const loadMine  = (key, fallback) => sameOwner ? load(key, fallback) : fallback

    // Hồ sơ mặc định theo vai trò; tài khoản thật (có uid) không nhận dữ liệu mẫu của sinh viên demo
    const roleDefault = fbUser?.role === 'teacher' ? DEFAULT_TEACHER_PROFILE
                      : ['admin', 'training', 'finance'].includes(fbUser?.role) ? DEFAULT_ADMIN_PROFILE
                      : uid ? BLANK_STUDENT_PROFILE : DEFAULT_PROFILE
    const defaultProfile = {
      ...roleDefault,
      name:  fbUser?.name  || roleDefault.name,
      email: roleDefault.email,
    }

    // ── Dữ liệu chung (tất cả user đọc chung) ──
    const dShared = {
      subjects:  ss.subjects ?? (FIREBASE_OK ? SEED.subjects : load('st_subjects', SEED.subjects)),
      deadlines: ss.deadlines ?? (FIREBASE_OK ? SEED.deadlines : load('st_deadlines', SEED.deadlines)),
      quizzes:   ss.quizzes ?? (FIREBASE_OK ? SEED.quizzes : load('st_quizzes', SEED.quizzes)),
      materials: ss.materials ?? (FIREBASE_OK ? SEED.materials : load('st_materials', SEED.materials)),
      homeworks: ss.homeworks ?? (FIREBASE_OK ? SEED.homeworks : load('st_homeworks', SEED.homeworks)),
      schedule:  ss.schedule ?? (FIREBASE_OK ? SEED.schedule : load('st_schedule', SEED.schedule)),
      exams:     ss.exams ?? (FIREBASE_OK ? SEED.exams : load('st_exams', SEED.exams)),
      news:      ss.news ?? (FIREBASE_OK ? SEED.news : load('st_news', SEED.news)),
      forms:     ss.forms ?? (FIREBASE_OK ? SEED.forms : load('st_forms', SEED.forms)),
    }

    // ── Dữ liệu cá nhân (mỗi user một bản) ──
    const dPersonal = {
      homeworkSubs: ps.homeworkSubs ?? loadMine('st_homeworkSubs', {}),
      submissions:  ps.submissions  ?? loadMine('st_submissions', []),
      profile:      ps.profile      ?? loadMine('st_profile',     defaultProfile),
      library:      ps.library      ?? loadMine('st_library',     SEED.library),
      contacts:     ps.contacts     ?? loadMine('st_contacts',    []),
    }

    Object.entries({ ...dShared, ...dPersonal }).forEach(([k, v]) => echo.current.mark(k, v))
    setSubjects    (dShared.subjects)
    setDeadlines   (dShared.deadlines)
    setQuizzes     (dShared.quizzes)
    setMaterials   (dShared.materials)
    setSchedule    (dShared.schedule)
    setExams       (dShared.exams)
    setNews        (dShared.news)
    setForms       (dShared.forms)
    setHomeworks   (dShared.homeworks)
    setHomeworkSubs(dPersonal.homeworkSubs)
    setSubmissions (dPersonal.submissions)
    // V3: kết quả trắc nghiệm chính thức do máy chủ ghi (quizResults), thay cho bản trình duyệt tự lưu trong userData
    if (uid && fbUser?.role === 'student' && isFirebaseReady()) {
      loadMyQuizResults()
        .then(rs => setSubmissions(rs.map(r => ({ quizId: r.quizId, answers: r.answers, score: r.score, correct: r.correct, total: r.total, submittedAt: r.submittedAt, userId: uid }))))
        .catch(e => console.warn('[Server] loadMyQuizResults:', e.message))
    }
    setProfile     (dPersonal.profile)
    setLibrary     (dPersonal.library)
    setContacts    (dPersonal.contacts)

    // Đồng bộ localStorage
    Object.entries(dShared).forEach(([k, v]) => save(`st_${k}`, v))
    Object.entries(dPersonal).forEach(([k, v]) => save(`st_${k}`, v))
    save('st_owner', ownerKey)

    dataReady.current = true

    if (isFirebaseReady()) {
      // V6: không còn tự ghi dữ liệu dùng chung (sharedData) lên Firestore khi thiếu key.
      // Dữ liệu chung chỉ do Admin/Giáo viên/Phòng Đào tạo nhập, hoặc `npm run seed` nạp vào Emulator.
      // Sync personal data nếu thiếu key
      if (uid) {
        const missingPersonal = personal ? Object.keys(dPersonal).filter(k => personal[k] === undefined) : Object.keys(dPersonal)
        if (missingPersonal.length > 0) {
          try {
            await Promise.all(missingPersonal.map(k => saveUserKey(uid, k, dPersonal[k])))
            console.info('[Firebase] Sync userData ✅:', missingPersonal.join(', '))
          } catch (e) { console.warn('[Firebase] Sync userData lỗi:', e.message) }
        }
      }
    }
  }, [])

  // ── Persistent login via Firebase onAuthStateChanged ──────────
  useEffect(() => {
    if (!FIREBASE_OK) { setAuthChecked(true); return }
    let latest = 0
    const unsub = onAuth(async (fbUser, authError) => {
      const turn = ++latest
      const stillCurrent = () => turn === latest
      try {
        if (fbUser) {
          const u = sessionUser(fbUser, await getUserProfile(fbUser.uid))
          if (!stillCurrent()) return
          setUser(u)
          userList.current.load()   // tải song song, không chờ dữ liệu khác; luôn hỏi máy chủ
          await loadAppData(fbUser.uid, u, stillCurrent)
          if (!stillCurrent()) return
        } else {
          // Chưa đăng nhập hoặc phiên hết hạn: về trang đăng nhập. Giữ dataReady = false để các useEffect không ghi gì
          // trước khi loadAppData tải xong dữ liệu thật của tài khoản.
          dataReady.current = false
          userList.current.reset()
          // Không hỏi được phiên mà trình duyệt này đang có người đăng nhập: báo lỗi, không coi là đã đăng xuất
          if (authError && load('st_user', null)) throw authError
          setUser(null)
        }
        setLoadError(null)
      } catch (e) {
        if (!stillCurrent()) return
        console.warn('[Server] tải dữ liệu:', e.message)
        dataReady.current = false
        setLoadError({ message: e.message })
      }
      setRetrying(false)
      setAuthChecked(true)
    })
    return unsub
  }, [loadAppData])

  // ── Login / Logout ────────────────────────────────────────────
  const handleLogin = async (u) => {
    setUser(u)
    save('st_user', u)
    if (!FIREBASE_OK) {
      await loadAppData(null, u)
      setAllUsers(DEMO_ACCOUNTS.map(a => ({ ...a, uid: a.id })))
    }
  }

  const handleRetry = () => { setRetrying(true); checkAuth() }   // hỏi lại phiên rồi đọc lại từ đầu qua onAuth ở trên

  const handleLogout = () => {
    dataReady.current = false
    setLoadError(null)
    // Đăng xuất cả phiên Firebase (trước đây chỉ xóa state → tải lại trang là tự đăng nhập lại tài khoản cũ)
    if (isFirebaseReady()) fbLogout().catch(e => console.warn('[Firebase] signOut:', e.message))
    setUser(null)
    save('st_user', null)
    setSubjects(SEED.subjects);     setDeadlines(SEED.deadlines)
    setHomeworks(SEED.homeworks);   setQuizzes(SEED.quizzes)
    setHomeworkSubs({})
    setMaterials(SEED.materials);   setSubmissions([])
    setSchedule(SEED.schedule);     setExams(SEED.exams)
    setNews(SEED.news);             setForms(SEED.forms)
    setProfile(FIREBASE_OK ? BLANK_STUDENT_PROFILE : DEFAULT_PROFILE); setLibrary(SEED.library)
    setContacts([])
    setPage('dashboard')
  }

  // ── Lọc dữ liệu theo môn học được phân quyền ─────────────────
  const uid = user?.uid || null


  // Phạm vi dữ liệu (utils/scope.js): môn được phân công; lịch học/lịch thi còn lọc theo LỚP HỌC PHẦN (lớp + môn)
  // để cùng một môn mở ở nhiều lớp, nhiều giáo viên thì mỗi người chỉ thấy lớp của mình.
  const mySubjects  = useMemo(() => scopeSubjects(user, subjects),   [subjects, user])
  const myDeadlines = useMemo(() => scopeBySubject(user, deadlines), [deadlines, user])

  // Ghép định nghĩa bài tập (chung) với trạng thái nộp bài của user hiện tại
  const homeworksView = useMemo(() =>
    homeworks.map(hw => ({
      ...hw,
      status: homeworkSubs[hw.id]?.status ?? 'pending',
      submission: homeworkSubs[hw.id] || null,
    })), [homeworks, homeworkSubs])

  const myHomeworks = useMemo(() => scopeBySubject(user, homeworksView), [homeworksView, user])
  const myQuizzes   = useMemo(() => scopeBySubject(user, quizzes),   [quizzes, user])
  const myMaterials = useMemo(() => scopeBySubject(user, materials), [materials, user])
  const mySchedule  = useMemo(() => scopeByClass(user, schedule),    [schedule, user])
  const myExams     = useMemo(() => scopeByClass(user, exams),       [exams, user])

  // ── Khoảng hiển thị dữ liệu: N năm học gần nhất (settings/retention, Admin đặt ở trang Quản trị) ──
  const [displayYears, setDisplayYears] = useState(DISPLAY_YEARS_DEFAULT)
  useEffect(() => {
    if (!user) return
    let alive = true
    getDocument('settings', 'retention')
      .then(d => { if (alive) setDisplayYears(clampDisplayYears(d?.displayYears ?? DISPLAY_YEARS_DEFAULT)) })
      .catch(e => console.warn('[Khoảng hiển thị]', e.message))
    return () => { alive = false }
  // eslint-disable-next-line react-hooks/exhaustive-deps -- chỉ đọc cấu hình khi đổi tài khoản
  }, [user?.uid])

  // ── Học phí của sinh viên (để nhắc công nợ đến hạn trên chuông thông báo) ──
  const [tuitionInfo, setTuitionInfo] = useState(null)   // { cfg, acc }
  useEffect(() => {
    if (!user || user.role !== 'student') { setTuitionInfo(null); return }
    let alive = true
    ;(async () => {
      try {
        const cfg = { ...DEFAULT_FINANCE_CONFIG, ...((await getDocument('financeConfig', 'current')) || {}) }
        const acc = (await getDocument('tuition', user.uid || user.id)) || {}
        if (alive) setTuitionInfo({ cfg, acc })
      } catch (e) { console.warn('[Học phí]', e.message) }
    })()
    return () => { alive = false }
  // eslint-disable-next-line react-hooks/exhaustive-deps -- chỉ đọc lại khi đổi tài khoản hoặc vai trò, không phải mỗi lần đối tượng user đổi
  }, [user?.uid, user?.role])

  // ── Phiếu xét tốt nghiệp của sinh viên (để nhắc việc Phòng Đào tạo yêu cầu bổ sung trên chuông thông báo) ──
  const [gradApp, setGradApp] = useState(null)
  useEffect(() => {
    if (!user || user.role !== 'student') { setGradApp(null); return }
    let alive = true
    getDocument('graduationApps', user.uid || user.id)
      .then(a => { if (alive) setGradApp(a || null) })
      .catch(e => console.warn('[Xét tốt nghiệp]', e.message))
    return () => { alive = false }
  // eslint-disable-next-line react-hooks/exhaustive-deps -- tải lại khi đổi tài khoản, vai trò hoặc trang; đối tượng user đổi tham chiếu không cần đọc lại
  }, [user?.uid, user?.role, page])

  // ── Thông báo: deadline sắp tới/quá hạn, lịch thi, thông báo giáo viên, học phí ──
  const notifications = useMemo(() => {
    if (!user) return []
    const subName = (id) => (subjects.find(s => s.id === id) || {}).name || 'Môn học'
    const list = []
    const academic = user.role !== 'finance'   // Phòng Tài chính không cần nhắc deadline / lịch thi
    if (academic) myDeadlines.forEach(d => {
      if (d.status === 'completed') return
      const days = getDaysUntil(d.dueDate)
      if (days > 7) return
      list.push({
        id: 'dl-' + d.id, page: 'deadlines',
        icon: days < 0 ? 'exclamation-triangle-fill' : 'alarm-fill',
        color: days < 0 ? '#e74a3b' : days <= 2 ? '#f6c23e' : '#4e73df',
        title: d.title,
        desc: `${subName(d.subjectId)} · ${days < 0 ? `Quá hạn ${-days} ngày` : days === 0 ? 'Đến hạn hôm nay' : days === 1 ? 'Hạn ngày mai' : `Còn ${days} ngày`}`,
        sort: days,
      })
    })
    if (academic) myExams.forEach(e => {
      const days = getDaysUntil(e.date)
      if (days < 0 || days > 14) return
      list.push({
        id: 'ex-' + e.id, page: 'schedule', icon: 'clipboard-check-fill', color: '#e67e22',
        title: scheduleText(user.role).notifExam + ': ' + subName(e.subjectId),
        desc: `${days === 0 ? 'Thi hôm nay' : days === 1 ? 'Thi ngày mai' : `Còn ${days} ngày`}${e.start ? ' · ' + e.start : ''}${e.room ? ' · ' + e.room : ''}`,
        sort: days + 0.5,
      })
    })
    if (academic) mySubjects.forEach(s => {
      if (s.note && s.note.trim())
        list.push({ id: 'note-' + s.id + '-' + s.note.trim().length, page: 'subjects', icon: 'megaphone-fill', color: '#1cc88a', title: 'Thông báo: ' + s.name, desc: s.note, sort: -1 })
    })
    if (tuitionInfo && user.role === 'student') {
      const sum = tuitionSummary(user, subjects, tuitionInfo.cfg, tuitionInfo.acc)
      const rem = tuitionReminder(sum, tuitionInfo.cfg)
      if (rem) list.push({ id: `fee-${tuitionInfo.cfg.dueDate}-${rem.level}-${sum.debt}`, page: 'tuition', icon: 'cash-coin',
        color: rem.level === 'overdue' ? '#e74a3b' : '#e67e22', title: 'Học phí ' + (tuitionInfo.cfg.semester || ''), desc: rem.text, sort: -2 })
      ;(tuitionInfo.acc.notices || []).slice(-3).forEach((n, i) => list.push({ id: `fee-notice-${n.at}-${i}-${(n.message || '').length}`, page: 'tuition',
        icon: 'envelope-paper-fill', color: '#e67e22', title: 'Phòng Tài chính thông báo', desc: n.message, sort: -1.5 }))
    }
    if (gradApp && user.role === 'student') {
      if (gradApp.status === 'needsFix') list.push({ id: `grad-fix-${gradApp.reviewedAt || ''}`, page: 'graduation', icon: 'mortarboard-fill', color: '#f6c23e',
        title: 'Phiếu xét tốt nghiệp cần bổ sung', desc: gradApp.review || 'Phòng Đào tạo yêu cầu bổ sung thông tin.', sort: -2.5 })
      ;(gradApp.notices || []).slice(-3).forEach((n, i) => list.push({ id: `grad-notice-${n.at}-${i}-${(n.message || '').length}`, page: 'graduation',
        icon: 'envelope-paper-fill', color: '#6f42c1', title: 'Phòng Đào tạo nhắc: xét tốt nghiệp', desc: n.message, sort: -2.4 }))
    }
    return list.sort((a, b) => a.sort - b.sort)
  }, [user, myDeadlines, myExams, mySubjects, subjects, tuitionInfo, gradApp])

  // Tin nhắn (Liên hệ) chưa đọc cũng là thông báo trong chuông: cùng một danh sách cho số đếm, tiêu đề tab và dòng trong chuông
  const [chatList, setChatList] = useState({ boxes: [], threads: [], total: 0 })
  const bellList = useMemo(() => mergeNotifications(notifications, chatNotifications(chatList)), [notifications, chatList])
  const unreadNotif = countUnread(bellList, notifSeen)
  const markNotifSeen = useCallback(() => {
    setNotifSeen(prev => { const ids = markSeen(prev, notifications); save('st_notif_seen', ids); return ids })
  }, [notifications])

  // Map: subjectId → [{ uid, name }] – giáo viên được phân công dạy môn đó
  const subjectTeacherMap = useMemo(() => {
    const map = {}
    allUsers
      .filter(u => u.role === 'teacher' && Array.isArray(u.subjectIds))
      .forEach(u => {
        ;(u.subjectIds || []).forEach(sid => {
          if (!map[sid]) map[sid] = []
          // classIds: các lớp giáo viên này dạy môn đó (rỗng = hồ sơ cũ chưa phân theo lớp)
          if (!map[sid].find(t => t.uid === u.uid)) map[sid].push({ uid: u.uid, name: u.name || u.username,
            classIds: (u.sections || []).filter(s => s.subjectId === sid).map(s => s.classId) })
        })
      })
    return map
  }, [allUsers])

  // Admin: callback sau khi gán môn xong (Admin.js đã tự ghi Firestore)
// Dùng để future-proof nếu cần sync global state
  const handleUpdateUserSubjects = useCallback((targetUid, newSubjectIds) => {}, [])

  // ── Profile save: trực tiếp Firebase, không qua useEffect ─────

  // Ghi lên Firestore TRƯỚC, thành công mới cập nhật state. Firestore Web SDK không báo lỗi khi mất mạng
  // mà giữ Promise chờ mãi → đặt thời hạn để giao diện không bị treo ở "Đang lưu…".
  const SAVE_TIMEOUT_MS = 10000
  const withTimeout = (p) => Promise.race([p, new Promise((_, rej) =>
    setTimeout(() => rej(new Error('Máy chủ chưa phản hồi. Kiểm tra kết nối mạng rồi lưu lại.')), SAVE_TIMEOUT_MS))])

  const handleProfileSave = useCallback(async (newProfile) => {
    const clean = { ...newProfile, name: (newProfile.name || '').trim() }
    if (uid && (user?.role === 'student' || user?.role === 'teacher')) {
      // Sinh viên/giáo viên chỉ được sửa email và số điện thoại; máy chủ bỏ qua mọi trường khác.
      // Sau khi lưu, đọc lại hồ sơ từ máy chủ để giao diện luôn hiển thị đúng dữ liệu đã được cấp.
      await withTimeout(saveUserKey(uid, 'profile', { email: clean.email || '', phone: clean.phone || '' }))
      try { await withTimeout(setUserProfile(uid, { phone: clean.phone || '' })) }
      catch (e) { throw new Error('Đã lưu hồ sơ nhưng chưa cập nhật được số điện thoại trong danh bạ: ' + e.message, { cause: e }) }
      const fresh = await withTimeout(loadUserData(uid))
      const saved = { ...(fresh?.profile || clean) }
      setProfile(saved); save('st_profile', saved)
      return
    }
    if (uid) {
      await withTimeout(saveUserKey(uid, 'profile', clean))
      // Đồng bộ tên + số điện thoại sang user/{uid} (Admin, Danh bạ đọc từ đây).
      // Rules chỉ cho chủ tài khoản sửa 2 trường này (V2).
      try {
        await withTimeout(setUserProfile(uid, { name: clean.name, phone: clean.phone || '' }))
      } catch (e) {
        setProfile(clean); save('st_profile', clean)
        throw new Error('Đã lưu hồ sơ nhưng chưa cập nhật được tên/số điện thoại trong danh bạ: ' + e.message, { cause: e })
      }
      setUser(u => u ? { ...u, name: clean.name || u.name } : u)
    }
    setProfile(clean)
    save('st_profile', clean)
  }, [uid, user?.role])

  // ── Ghi nhật ký hoạt động (chỉ sinh viên) cho trang Quản lý lớp học ──
  const trackActivity = useCallback((event) => {
    if (!user || user.role !== 'student') return
    const ev = { ...event, at: new Date().toISOString().split('T')[0] }
    if (uid && isFirebaseReady()) {
      logActivity(uid, { name: user.name, username: user.username }, ev).catch(e => console.warn('[Firebase] logActivity:', e.message))
    } else {
      // Demo: lưu localStorage
      const all = load('st_activities', [])
      let rec = all.find(a => a.uid === user.uid)
      if (!rec) { rec = { uid: user.uid, name: user.name, username: user.username, subjectIds: user.subjectIds || [], events: [] }; all.push(rec) }
      rec.events.push(ev)
      save('st_activities', all)
    }
  }, [user, uid])

  // ── Tải toàn bộ nhật ký hoạt động (admin/giáo viên) ──
  const fetchActivities = useCallback(async () => {
    // Điểm trắc nghiệm lấy từ kết quả chính thức của máy chủ (quizResults), không từ sự kiện `quiz` trong nhật ký.
    // Chỉ máy chủ bản cũ (chưa có endpoint, 404) mới dùng lại nhật ký; lỗi khác ném ra để Bảng điểm / Báo cáo lớp báo lỗi.
    if (isFirebaseReady()) return loadOfficialActivities(loadAllActivities, loadAllQuizResults)
    // Demo: gộp dữ liệu mẫu + nhật ký đã ghi ở localStorage
    const map = new Map()
    SAMPLE_ACTIVITY.forEach(a => map.set(a.uid, { ...a, events: [...a.events] }))
    load('st_activities', []).forEach(a => {
      if (map.has(a.uid)) { const m = map.get(a.uid); m.events = [...m.events, ...a.events] }
      else map.set(a.uid, a)
    })
    return Array.from(map.values())
  }, [])

  // ── Sinh viên nộp bài / đánh dấu hoàn thành bài tập ──
  const handleHomeworkSubmit = useCallback((hw, data = {}) => {
    setHomeworkSubs(prev => ({
      ...prev,
      [hw.id]: {
        status: data.status || 'completed',
        url:  data.url  || '',
        fileName: data.fileName || '',
        note: data.note || '',
        at:   new Date().toISOString().split('T')[0],
      },
    }))
    if (user?.role === 'student') trackActivity({ type: 'homework', subjectId: hw.subjectId, refId: hw.id, refTitle: hw.title, url: data.url || '', fileName: data.fileName || '', note: data.note || '' })
    // "Cập nhật bài nộp" bằng tệp mới: máy chủ xóa tệp cũ của chính sinh viên cho bài này (giữ tệp vừa nộp)
    if (user?.role === 'student' && isFirebaseReady() && String(data.url || '').startsWith('/uploads/submissions/')) {
      pruneHomeworkFiles(hw.id, data.url).catch(e => console.warn('[Server] dọn tệp bài nộp cũ:', e.message))
    }
  }, [user, trackActivity])

  // Hủy nộp / bỏ đánh dấu hoàn thành. Máy chủ xóa thật homeworkSubs[id], sự kiện nộp trong nhật ký và tệp bài nộp;
  // ghi lại userData bằng merge không xóa được khóa nên trước đây tải lại trang thì bài nộp quay lại (lỗi thử tay 01/12).
  const handleHomeworkUndo = useCallback(async (hwId) => {
    if (user?.role === 'student' && uid && isFirebaseReady()) {
      try {
        await cancelHomeworkSubmission(hwId)
      } catch (e) {
        console.warn('[Server] hủy nộp:', e.message)
        setSyncError('Chưa hủy được bài nộp: ' + e.message + '. Bài nộp vẫn được giữ, hãy thử lại.')
        return
      }
    }
    setHomeworkSubs(prev => { const ng = { ...prev }; delete ng[hwId]; return ng })
  }, [user?.role, uid])

  // ── Sync localStorage + Firestore (chỉ sau khi data load xong) ─
  // Dữ liệu CHUNG → sharedData/global (chỉ admin/teacher ghi, student chỉ đọc)
  const canWriteShared = user?.role === 'admin' || user?.role === 'teacher' || user?.role === 'training'

  // Lỗi L1 (kiểm thử PR56 trên web thật): trước đây lỗi lưu bị bỏ qua. Máy chủ từ chối (vd. 409 bớt môn còn dữ liệu
  // mà trang chưa biết) thì giao diện vẫn giữ bản bị từ chối, và mọi lần lưu khóa đó sau này cũng bị từ chối theo.
  // Nay: báo lỗi, tải lại khóa đó (và dữ liệu đang chặn) từ máy chủ, đặt lại state; echo bỏ qua lần lưu ngược của bản vừa tải.
  const mayPost = postScopes(user).length > 0
  const sharedSetters = { subjects: setSubjects, deadlines: setDeadlines, quizzes: setQuizzes, materials: setMaterials,
    homeworks: setHomeworks, schedule: setSchedule, exams: setExams, news: setNews, forms: setForms }
  const persistShared = useCallback((key, value) => {
    save(`st_${key}`, value)
    // tin và biểu mẫu: theo quyền đăng (Phòng Tài chính, giáo viên được phân công); các khóa khác theo vai trò
    const allowed = key === 'news' || key === 'forms' ? mayPost : canWriteShared
    if (!allowed || echo.current.skip(key, value)) return
    saveSharedKey(key, value).catch(async (e) => {
      console.warn(`[Server] lưu ${key}:`, e.message)
      setSyncError(await recoverFromSaveError(key, e, {
        loadShared: loadSharedData, setters: sharedSetters, echo: echo.current, store: (k, v) => save(`st_${k}`, v),
      }))
    })
  }, [canWriteShared, mayPost])   // eslint-disable-line -- sharedSetters chỉ gồm hàm set của useState, không đổi giữa các lần render

  useEffect(() => {
    if (!dataReady.current) return
    persistShared('subjects', subjects)
  }, [subjects, persistShared])

  useEffect(() => {
    if (!dataReady.current) return
    persistShared('deadlines', deadlines)
  }, [deadlines, persistShared])

  useEffect(() => {
    if (!dataReady.current) return
    persistShared('quizzes', quizzes)
  }, [quizzes, persistShared])

  useEffect(() => {
    if (!dataReady.current) return
    persistShared('materials', materials)
  }, [materials, persistShared])

  useEffect(() => {
    if (!dataReady.current) return
    persistShared('homeworks', homeworks)
  }, [homeworks, persistShared])

  useEffect(() => {
    if (!dataReady.current) return
    persistShared('schedule', schedule)
  }, [schedule, persistShared])

  useEffect(() => {
    if (!dataReady.current) return
    persistShared('exams', exams)
  }, [exams, persistShared])

  useEffect(() => {
    if (!dataReady.current) return
    persistShared('news', news)
  }, [news, persistShared])

  useEffect(() => {
    if (!dataReady.current) return
    persistShared('forms', forms)
  }, [forms, persistShared])

  // L36: chuông chỉ có deadline, lịch thi đọc lúc mở trang. Đọc lại mỗi 60 giây và khi quay lại tab để thấy mục mới mà không phải tải lại trang
  const sharedNow = useRef({})
  sharedNow.current = { deadlines, exams }
  useEffect(() => {
    if (!user?.uid || !isFirebaseReady()) return
    let alive = true, busy = false
    const tick = () => {
      if (busy || document.hidden || !dataReady.current) return
      busy = true
      refreshShared(['deadlines', 'exams'], {
        loadShared: () => loadSharedData().then(d => (alive ? d : null)),   // đã đăng xuất hoặc đổi tài khoản thì bỏ kết quả
        current: () => sharedNow.current, setters: sharedSetters, echo: echo.current, store: (k, v) => save(`st_${k}`, v),
      }).catch(e => console.warn('[Server] đọc lại dữ liệu chung:', e?.message)).finally(() => { busy = false })
    }
    const poll = setInterval(tick, 60000)
    document.addEventListener('visibilitychange', tick)
    return () => { alive = false; clearInterval(poll); document.removeEventListener('visibilitychange', tick) }
  }, [user?.uid])   // eslint-disable-line react-hooks/exhaustive-deps -- sharedSetters chỉ gồm hàm set của useState, không đổi giữa các lần render

  // Dữ liệu CÁ NHÂN → userData/{uid}
  useEffect(() => {
    if (!dataReady.current) return
    save('st_homeworkSubs', homeworkSubs)
    if (uid && !echo.current.skip('homeworkSubs', homeworkSubs)) saveUserKey(uid, 'homeworkSubs', homeworkSubs)
  }, [homeworkSubs, uid])

  useEffect(() => {
    if (!dataReady.current) return
    save('st_submissions', submissions)
    if (uid && !echo.current.skip('submissions', submissions)) saveUserKey(uid, 'submissions', submissions)
  }, [submissions, uid])

  useEffect(() => {
    if (!dataReady.current) return
    save('st_library', library)
    if (uid && !echo.current.skip('library', library)) saveUserKey(uid, 'library', library)
  }, [library, uid])

  useEffect(() => {
    if (!dataReady.current) return
    save('st_contacts', contacts)
    if (uid && !echo.current.skip('contacts', contacts)) saveUserKey(uid, 'contacts', contacts)
  }, [contacts, uid])

  useEffect(() => { save('st_settings', settings); applySettings(settings) }, [settings])
  useEffect(() => { applySettings(load('st_settings', DEFAULT_SETTINGS)) }, [])

  const [contactIntent, setContactIntent] = useState(null)    // nơi nhận + ngữ cảnh khi mở Liên hệ từ nút ở trang khác
  const navigate = (pg, filter = {}) => {
    setPage(pg)
    setContactIntent(null)
    if (pg === 'deadlines') setDlFilter({ ...filter, _ts: Date.now() })
  }

  // ── Hỗ trợ trực tuyến: nhận tin nhắn thời gian thực, đếm chưa đọc, thông báo cho người đang online ──
  // Mục Công bố khóa luận chỉ hiện với sinh viên có đề tài; vai trò khác không bị ẩn
  const [thesisOwner, setThesisOwner] = useState('')       // uid sinh viên đã xác nhận có đề tài
  useEffect(() => {
    if (user?.role !== 'student') return
    const uid = user.uid || user.id
    hasOwnThesis(uid).then(yes => setThesisOwner(yes ? uid : '')).catch(() => {})
  }, [user?.uid, user?.id, user?.role])
  const hiddenPages = user?.role === 'student' && thesisOwner !== (user.uid || user.id) ? ['theses'] : []

  const [chatUnread, setChatUnread] = useState(0)
  const [chatToasts, setChatToasts] = useState([])
  const pageRef = useRef(page)
  useEffect(() => { pageRef.current = page }, [page])
  useEffect(() => {
    if (!user?.uid || !isFirebaseReady()) return
    const own = ownBox({ uid: user.uid, role: user.role })
    const refresh = () => Promise.all([
      chatStatus(),
      user.role === 'admin' ? { boxes: [] } : chatBoxes().catch(() => ({ boxes: [] })),
      own ? chatThreads().catch(() => ({ threads: [] })) : { threads: [] },
    ]).then(([st, b, t]) => { setChatUnread(st.unread); setChatList({ boxes: b.boxes || [], threads: t.threads || [], total: st.unread || 0 }) }).catch(() => {})
    refresh()
    startRealtime()
    const off = subscribeChat((ev) => {
      if (ev.type === 'chat') {
        const mine = ev.thread === user.uid          // hội thoại mình hỏi; ngược lại là hộp thư mình nhận
        const incoming = mine ? ev.msg.fromStaff : !ev.msg.fromStaff
        const watching = pageRef.current === 'contact' && !document.hidden
        if (incoming && !watching) {
          const name = mine ? ev.boxName : (ev.fromName || 'Người dùng')
          const text = ev.msg.text || 'Đã gửi tệp đính kèm'
          const intent = mine ? { box: ev.box } : { thread: ev.thread }
          setChatToasts(ts => [...ts.slice(-2), { id: ev.msg.id, name, text, intent }])
          beep()
          if (document.hidden) {   // điện thoại (PWA/Chrome Android) chỉ cho hiện thông báo hệ điều hành qua service worker
            showSystemNotification(name + ' vừa nhắn tin', text, { tag: 'chat-' + ev.thread, page: 'contact', intent })
              .then(ok => { if (!ok) desktopNotify(name + ' vừa nhắn tin', text, 'chat-' + ev.thread, () => openContact(intent)) })
          }
        }
        refresh()
      } else if (ev.type === 'read' || ev.type === 'hello' || (ev.type === 'conn' && ev.connected)) refresh()
    })
    const poll = setInterval(refresh, 60000)
    return () => { off(); clearInterval(poll); stopRealtime(); setChatUnread(0); setChatList({ boxes: [], threads: [], total: 0 }) }
  }, [user?.uid, user?.role])
  useEffect(() => {
    const base = 'StudyTask – Quản lý Học tập Sinh viên'
    document.title = tabTitle(base, unreadNotif)
    // Số trên biểu tượng ứng dụng đã cài (Android/iOS/máy tính hỗ trợ), cùng số với chuông
    try { if (unreadNotif > 0) navigator.setAppBadge?.(unreadNotif); else navigator.clearAppBadge?.() } catch { /* không hỗ trợ */ }
  }, [unreadNotif])
  const closeToast = useCallback((id) => setChatToasts(ts => ts.filter(t => t.id !== id)), [])

  // ── Nhắc deadline khi trang đang mở ([D3] mục 17) ──
  // Chỉ sinh viên; cùng danh sách với chuông thông báo, nhắc deadline đến hạn hôm nay/ngày mai, mỗi mốc một lần.
  // Có quyền thông báo thì hiện thông báo của hệ điều hành (qua service worker), chưa có thì hiện ô nổi trong trang.
  // Không có thông báo đẩy từ máy chủ: đóng hẳn trang/ứng dụng thì không nhắc.
  const remindData = useRef(null)
  remindData.current = { deadlines: myDeadlines, subjects, on: settings.deadlineReminder !== false }
  const remindCheck = useRef(() => {})
  useEffect(() => {
    if (!user?.uid || user.role !== 'student') { remindCheck.current = () => {}; return }
    const storeKey = 'st_dl_remind_' + user.uid
    let busy = false
    const check = async () => {
      const { deadlines: dls, subjects: subs, on } = remindData.current
      if (!on || busy || !dataReady.current) return
      busy = true
      try {
        const sent = pruneSent(load(storeKey, []), dls)
        const items = dueReminders(dls, subs, sent, getDaysUntil)
        let shown = false
        if (items.length) {
          const msg = reminderMessage(items)
          shown = await showSystemNotification(msg.title, msg.body, { tag: 'studytask-deadline', page: 'deadlines' })
          if (!shown && !document.hidden) {
            setChatToasts(ts => [...ts.slice(-2), { id: 'dl-' + Date.now(), icon: 'alarm-fill', name: msg.title, text: msg.body, page: 'deadlines' }])
            shown = true
          }
        }
        save(storeKey, shown ? [...sent, ...items.map(i => i.key)] : sent)
      } finally { busy = false }
    }
    remindCheck.current = check
    const timer = setInterval(check, CHECK_EVERY_MS)
    const onVisible = () => { if (!document.hidden) check() }
    document.addEventListener('visibilitychange', onVisible)
    return () => { clearInterval(timer); document.removeEventListener('visibilitychange', onVisible); remindCheck.current = () => {} }
  }, [user?.uid, user?.role])
  // Kiểm lại ngay khi dữ liệu deadline tải xong/thay đổi hoặc vừa bật nhắc (đợi 2 giây cho dữ liệu ổn định)
  useEffect(() => {
    const id = setTimeout(() => remindCheck.current(), 2000)
    return () => clearTimeout(id)
  }, [myDeadlines, settings.deadlineReminder, user?.uid])
  // Bấm vào thông báo: service worker (hoặc thông báo trên máy tính) yêu cầu mở trang Deadline
  useEffect(() => {
    const open = (page) => { if (page) { setPage(page); if (page === 'deadlines') setDlFilter({ _ts: Date.now() }) } }
    const fromSw = (e) => { if (e.data?.type === 'studytask-open') { if (e.data.page === 'contact') window.dispatchEvent(new CustomEvent('studytask-open', { detail: { page: 'contact', intent: e.data.intent } })); else open(e.data.page) } }
    const fromPage = (e) => { open(e.detail?.page); if (e.detail?.page === 'contact') { setContactIntent({ ...e.detail.intent, _ts: Date.now() }); window.scrollTo(0, 0) } }
    navigator.serviceWorker?.addEventListener('message', fromSw)
    window.addEventListener('studytask-open', fromPage)
    return () => { navigator.serviceWorker?.removeEventListener('message', fromSw); window.removeEventListener('studytask-open', fromPage) }
  }, [])
  const handleAvatarChange = useCallback((url) => setUser(u => u ? { ...u, avatar: url } : u), [])

  // Tải trước mã các trang sau khi đăng nhập, để chuyển trang không phải chờ
  const signedIn = !!user
  useEffect(() => {
    if (!signedIn) return
    const t = setTimeout(() => PAGE_LIST.forEach(p => p.preload()), 2000)
    return () => clearTimeout(t)
  }, [signedIn])

  if (!authChecked) {
    return h('div', { className: 'login-page' },
      h('div', { className: 'text-center' },
        h('div', { className: 'spinner-border text-primary', style: { width: '2.5rem', height: '2.5rem' } }),
        h('p', { className: 'mt-3 text-muted' }, 'Đang kiểm tra phiên đăng nhập…')
      )
    )
  }

  if (loadError) return h(LoadError, { message: loadError.message, busy: retrying, onRetry: handleRetry, onLogout: handleLogout })
  if (!user) return h(Login, { onLogin: handleLogin })

  return h(window.React.Fragment, null,
    h(Navbar, { user, profile, currentPage: page, onNavigate: navigate, onLogout: handleLogout, onOpenSettings: () => setShowSettings(true), onToggleSidebar: () => setSidebarOpen(v => !v), notifications: bellList, unreadNotif, onOpenNotifications: markNotifSeen }),
    h('div', { className: 'app-layout' },
      h(Sidebar, { user, currentPage: page, onNavigate: navigate, open: sidebarOpen, onClose: () => setSidebarOpen(false), badges: { contact: chatUnread }, hidden: hiddenPages }),
      h('main', { className: 'app-main' },
        user.role !== 'student' && USER_LIST_PAGES.includes(page) && (page !== 'dashboard' || ['finance', 'admin'].includes(user.role)) && (usersStatus === 'loading' || usersStatus === 'error') &&
          h('div', { className: `alert alert-${usersStatus === 'error' ? 'danger' : 'info'} small d-flex align-items-center gap-2 mx-3 mt-3 mb-0`, role: 'status' },
            usersStatus === 'loading'
              ? h(window.React.Fragment, null, h('span', { className: 'spinner-border spinner-border-sm' }), 'Đang tải danh sách tài khoản…')
              : h(window.React.Fragment, null, h('i', { className: 'bi bi-exclamation-triangle-fill' }),
                  h('span', { className: 'flex-grow-1' }, 'Chưa tải được danh sách tài khoản nên số liệu trên trang có thể thiếu.'),
                  h('button', { className: 'btn btn-sm btn-outline-danger', onClick: () => userList.current.load() }, 'Tải lại'))),
        h(Suspense, { fallback: h('div', { className: 'text-center p-5', role: 'status' }, h('div', { className: 'spinner-border text-primary' })) },
          page === 'dashboard'  && h(Dashboard,  { user, subjects: mySubjects, allSubjects: subjects, deadlines: myDeadlines, homeworks: myHomeworks, schedule: mySchedule, exams: myExams, quizzes: myQuizzes, submissions, news, allUsers, chatUnread, onNavigate: navigate, hidden: hiddenPages }),
          page === 'subjects'   && h(Subjects,   { subjects: mySubjects, setSubjects, deadlines: myDeadlines, homeworks: myHomeworks, setHomeworks, materials: myMaterials, setMaterials, role: user.role, subjectTeacherMap, user, quizzes: myQuizzes, submissions, setSubmissions, exams: myExams, onNavigate: navigate, onActivity: trackActivity, onSubmitHomework: handleHomeworkSubmit, onUndoHomework: handleHomeworkUndo, usageData: { schedule, exams, deadlines, homeworks, materials, quizzes, users: allUsers }, displayYears }),
          page === 'deadlines'  && h(Deadlines,  { subjects: mySubjects, deadlines: myDeadlines, setDeadlines, filterPreset: dlFilter, role: user.role, displayYears }),
          page === 'statistics' && h(Statistics, { subjects: mySubjects, deadlines: myDeadlines, homeworks: myHomeworks }),
          page === 'profile'    && h(Profile,    { profile, setProfile, onSave: handleProfileSave, subjects: mySubjects, deadlines: myDeadlines, homeworks: myHomeworks, user, onAvatarChange: handleAvatarChange }),
          page === 'library'    && h(Library),
          page === 'contact'    && h(Contact,    { key: contactIntent?._ts || 0, user, subjects, intent: contactIntent }),
          page === 'quiz'       && h(Quiz,       { quizzes: myQuizzes, setQuizzes, submissions, setSubmissions, subjects: mySubjects, user, role: user.role, onActivity: trackActivity, exams: myExams, onNavigate: navigate }),
          page === 'schedule'   && h(Schedule,   { schedule: mySchedule, setSchedule, exams: myExams, setExams, subjects: mySubjects, subjectTeacherMap, role: user.role, user, allUsers, quizzes: myQuizzes, submissions, setSubmissions, displayYears }),
          page === 'tools'      && h(Tools,      { user, deadlines: myDeadlines, exams: myExams, subjects: mySubjects, materials: myMaterials, quizzes: myQuizzes, homeworks: myHomeworks, submissions }),
          page === 'news'       && h(News,       { news, setNews, user }),
          page === 'forms'      && h(Forms,      { forms, setForms, user }),
          page === 'calendar'   && h(MonthCalendar, { schedule: mySchedule, exams: myExams, subjects: mySubjects, onNavigate: navigate, role: user.role }),
          page === 'tuition'    && ['student', 'finance', 'admin'].includes(user.role) && h(Tuition, { user, allUsers, subjects }),
          page === 'grading'    && h(GradingPolicy, { user, subjects: mySubjects, quizzes: myQuizzes, homeworks }),
          page === 'curriculum' && ['training', 'admin'].includes(user.role) && h(Curriculum, { subjects, setSubjects, schedule, exams, deadlines, homeworks, materials, quizzes, allUsers }),
          page === 'graduation' && ['student', 'training', 'admin'].includes(user.role) && h(Graduation, { user, profile, subjects, onNavigate: navigate }),
          page === 'theses'     && !hiddenPages.includes('theses') && h(Theses, { user, allUsers }),
          page === 'transcript' && user.role === 'student' && h(Transcript, { user, profile, subjects, mySubjects }),
          page === 'directory'  && ['teacher', 'training', 'finance'].includes(user.role) && h(Directory, { allUsers, subjects, role: user.role, user }),
          page === 'reports'    && (user.role === 'admin' || user.role === 'teacher') && h(Reports, { subjects: mySubjects, quizzes: myQuizzes, materials: myMaterials, homeworks, allUsers, user, fetchActivities }),
          page === 'admin'      && user.role === 'admin' && h(Admin, { subjects, deadlines, homeworks: homeworksView, onUpdateUserSubjects: handleUpdateUserSubjects, allUsers, quizzes, fetchActivities, schedule, exams, materials, displayYears, onDisplayYears: setDisplayYears }),
        ),
      )
    ),
    syncError && h('div', { className: 'alert alert-danger alert-dismissible shadow small position-fixed start-50 translate-middle-x mb-0', role: 'alert',
        style: { top: 72, zIndex: 2000, width: 'calc(100% - 32px)', maxWidth: 560 } },
      h('i', { className: 'bi bi-exclamation-triangle-fill me-2' }), syncError,
      h('button', { className: 'btn-close', 'aria-label': 'Đóng', onClick: () => setSyncError(null) })),
    NAV_ITEMS.find(n => n.key === 'tools').roles.includes(user.role) && h(QuickNote, { key: ownerOf(user), owner: ownerOf(user) }),
    h(ChatNotifier, { toasts: chatToasts, onClose: closeToast, onOpen: (t) => { closeToast(t.id); if (t.page) navigate(t.page); else openContact(t.intent) } }),
    showSettings && h(SettingsDrawer, { settings, role: user.role, onChange: (s) => setSettings(s), onClose: () => setShowSettings(false) }),
    !showSettings && h('button', { className: 'fab-settings', title: 'Tùy chỉnh giao diện', onClick: () => setShowSettings(true) },
      h('i', { className: 'bi bi-palette-fill' })
    )
  )
}

const root = window.ReactDOM.createRoot(document.getElementById('root'))
root.render(h(App, null))
