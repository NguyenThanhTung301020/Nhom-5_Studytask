// utils/gradeEvents.js – Điểm trắc nghiệm chính thức và lượt nộp bài của một sinh viên, để Bảng điểm sinh viên và
// trang Xét tốt nghiệp tính giống Bảng điểm của giáo viên (cùng nguồn: quizResults và nhật ký activities).
import { isFirebaseReady, loadMyQuizResults, loadAllQuizResults } from './firebase.js'
import { getDocument } from './store.js'
import { load } from './helpers.js'
import { loadOfficialActivities } from './quizScores.js'

// self: sinh viên tự xem (chỉ lấy kết quả của mình); ngược lại là Admin/Phòng Đào tạo xem hộ.
// Phòng Đào tạo không có quyền đọc nhật ký của sinh viên (403): chỉ mất dấu "đã nộp, chưa chấm" ở cột tính chuyên cần.
export async function loadGradeEvents(uid, { self = false } = {}) {
  if (!isFirebaseReady()) return load('st_activities', []).find(a => a.uid === uid)?.events || []
  const acts = await loadOfficialActivities(
    async () => {
      const doc = await getDocument('activities', uid).catch(e => { if (self) throw e; return null })
      return [{ uid, events: doc?.events || [] }]
    },
    async () => self ? (await loadMyQuizResults()).map(r => ({ ...r, uid })) : (await loadAllQuizResults()).filter(r => r.uid === uid))
  return acts.find(a => a.uid === uid)?.events || []
}
