// tests/logic.test.mjs – Kiểm thử phần tính toán (không cần Emulator)
// Chạy: npm run test:logic
// Các ví dụ số lấy từ tài liệu "Tỉ lệ và cách tính trọng số điểm theo loại môn".
import { test, describe } from 'node:test'
import { readFileSync } from 'node:fs'
import assert from 'node:assert/strict'

import {
  PRESETS, LIMITS, round1, homeworkScore, attendanceByRatio, attendanceByPenalty, attendanceCombined,
  subjectScore, autoWeights, suggestDropLowest, validatePolicy, defaultPolicy, effectivePolicy, attendanceFromData,
  subjectColumns, countedColumns, evaluateStudentSubject, isGuidedSubject,
} from '../utils/grading.js'
import { tuitionSummary, tuitionReminder, tuitionLines } from '../utils/tuition.js'
import { thesisMembers, thesisNames, isThesisMember, memberFields, isThesisCompleted } from '../utils/theses.js'
import { buildTranscript, summarize as transcriptSummary } from '../utils/transcript.js'
import { checkCurriculum, missingCourses, subjectUsage, subjectUsageDetail, addCourseToModule } from '../utils/curriculum.js'
import { isHttpUrl, csvCell, toCSV, excelText } from '../utils/sanitize.js'
import { summarizeSystem } from '../utils/systemStats.js'
import { applyQuizResults, resultToEvent, loadOfficialActivities, isMissingEndpoint, quizDuePassed, countSubmissionsByQuiz } from '../utils/quizScores.js'
import { TIET, SESSIONS, sessionOfTiet, blockFits, blockTime, blockStarts, tietRangeOf, tietLabel, mondayOf, weekDates, addDays, tkbDay, classOnDate, termWeekNumber, weekRangeLabel, monthEvents, monthGrid } from '../utils/periods.js'
import { scheduleText, navLabel } from '../utils/roleText.js'
import { serverRejected, keysToReload, saveErrorText, echoGuard, recoverFromSaveError, USAGE_KEYS, refreshShared } from '../utils/sharedSync.js'
import { GENRES, genreOf, foldText, filterBooks, sortBooks, genreCounts, formatSize, bookFileUrl, sourceLine, safeSourceUrl } from '../utils/library.js'
import { hasRoomQuiz, canUseRoomQuiz, examWindow, examPhase, quizzesForExam, formatCountdown, validAccessCode, examErrorText, isExamQuiz, quizOver } from '../utils/exams.js'
import { teacherSections, scopeBySubject, scopeByClass, studentInScope, classCatalog, classOptionsForSubject, classesInItems, semestersOf, visibleTeachers, sortBySemester, scopeSubjects, termLabel, semesterLabel, yearOfStudy, termOfYear, studyYear, khungPosition, currentTerm, termKey, offeringTitle, inTerm, inKhoa, khoaChoices, termChoices, defaultTermSel, groupOfferings, groupTitle, semesterLabel as semLabel2, isUpcoming, openedSubjects } from '../utils/scope.js'
import { parseClassList, validateRow, usernameOf, MAX_ROWS } from '../utils/classImport.js'
import { recentFrom, itemStartYear, isOldItem, splitTermChoices, clampDisplayYears, TERM_RECENT, TERM_OLD, namHocFrom, subjectNote } from '../utils/scope.js'

import { buildPdf, fitToPage, scaleDown, outputName, sizeText as fileSize, moveItem } from '../utils/fileTools.js'
import { toLetter, neededFinal, secondsLeft, openDeadlines, pomoStats, upcomingExams, parseTopics, buildStudyPlan, replan, planProgress, dayLabel, GOAL_TARGETS, LETTER_SCALE, suggestTarget, myEvaluation, goalParts, manualScore, mergeScores, goalAnalysis, subjectGroups, studyItems, planTopics, topicDates, migratePlans } from '../utils/studyTools.js'
import { ownerOf, readNote, writeNote, readPanel, writePanel, adoptLegacy, noteFileText, noteFileName, clampPos, defaultPos } from '../utils/quickNote.js'
import { sessionUser } from '../utils/sessionUser.js'
import { remindLevel, reminderKey, dueReminders, reminderMessage, pruneSent } from '../utils/pwa.js'
const w = (p) => ({ cc: p.cc, bt: p.bt, gk: p.gk, ck: p.ck })
const sum = (o) => o.cc + o.bt + o.gk + o.ck

describe('Quy chế điểm – mục 2: bộ trọng số', () => {
  test('mọi bộ gợi ý có tổng 100%', () => {
    for (const p of Object.values(PRESETS)) assert.equal(sum(p), 100)
  })
  test('mọi bộ gợi ý nằm trong giới hạn nhóm của nó', () => {
    for (const [key, p] of Object.entries(PRESETS)) {
      const errs = validatePolicy({ preset: key, auto: false, weights: w(p) }, { nCounted: 5 })
        .filter(e => e.includes('giới hạn'))
      assert.deepEqual(errs, [], key)
    }
  })
})

describe('Quy chế điểm – mục 7: ví dụ tính tổng hợp', () => {
  test('L1: 9,0 / 7,0 / 6,5 / 7,0 → 7,1', () => {
    const r = subjectScore({ weights: w(PRESETS.L1) }, { cc: 9, bt: 7, gk: 6.5, ck: 7 })
    assert.equal(r.final, 7.1)
  })
  test('H1: 9,0 / 8,0 / – / 7,5 → 7,9 (không có giữa kỳ)', () => {
    const r = subjectScore({ weights: w(PRESETS.H1) }, { cc: 9, bt: 8, gk: null, ck: 7.5 })
    assert.equal(r.final, 7.9)
  })
  test('Môn 3 TC (2 LT + 1 TH): (7,1×2 + 7,9×1)/3 = 7,37 → 7,4', () => {
    const r = subjectScore(
      { weights: w(PRESETS.L1), practice: { enabled: true, theoryCredits: 2, practiceCredits: 1 } },
      { cc: 9, bt: 7, gk: 6.5, ck: 7, th: 7.9 })
    assert.equal(r.final, 7.4)
  })
  test('thiếu điểm cuối kỳ → chưa có điểm môn, có điểm tạm tính', () => {
    const r = subjectScore({ weights: w(PRESETS.L1) }, { cc: 9, bt: 7, gk: 6.5, ck: null })
    assert.equal(r.final, null)
    assert.deepEqual(r.missing, ['ck'])
    assert.equal(r.provisional, round1((10 * 9 + 15 * 7 + 20 * 6.5) / 45))
  })
})

describe('Quy chế điểm – mục 3: tỉ lệ quá trình / cuối kỳ', () => {
  const cases = [  // [quá trình, cuối kỳ, 50/50, 70/30, 30/70]
    [9, 5, 7.0, 7.8, 6.2], [6, 9, 7.5, 6.9, 8.1], [7, 7, 7.0, 7.0, 7.0],
  ]
  for (const [qt, ck, a, b, c] of cases) {
    test(`QT ${qt}, CK ${ck}`, () => {
      const f = (wq) => round1(wq / 100 * qt + (100 - wq) / 100 * ck)
      assert.deepEqual([f(50), f(70), f(30)], [a, b, c])
    })
  }
})

describe('Quy chế điểm – mục 4: bài tập', () => {
  test('bỏ bài thấp nhất: 8,6,9,4,7 → 6,8 (không bỏ) và 7,5 (bỏ 1)', () => {
    const items = [8, 6, 9, 4, 7].map(score => ({ score }))
    assert.equal(round1(homeworkScore(items, 0)), 6.8)
    assert.equal(round1(homeworkScore(items, 1)), 7.5)
  })
  test('trung bình có hệ số', () => {
    assert.equal(homeworkScore([{ score: 6, k: 1 }, { score: 9, k: 2 }], 0), 8)
  })
  test('bài chưa có điểm không tính', () => {
    assert.equal(homeworkScore([{ score: null }, { score: 8 }], 0), 8)
  })
  test('số bài bỏ theo bảng: 3→0, 5→1, 8→1, 12→2', () => {
    assert.deepEqual([3, 5, 8, 12].map(suggestDropLowest), [0, 1, 1, 2])
  })
  test('tự chuyển tỉ lệ theo số bài (L2): luôn tổng 100% và trong giới hạn', () => {
    for (let n = 0; n <= 15; n++) {
      const { weights } = autoWeights('L2', n)
      assert.equal(sum(weights), 100, `n=${n}`)
      for (const k of ['cc', 'bt', 'gk', 'ck']) {
        if (n === 0 && k === 'bt') continue
        assert.ok(weights[k] >= LIMITS.qt[k][0] && weights[k] <= LIMITS.qt[k][1], `n=${n} ${k}=${weights[k]}`)
      }
    }
  })
  test('nhiều bài thì trọng số bài tập tăng (L1: 2 bài < 8 bài)', () => {
    assert.ok(autoWeights('L1', 2).weights.bt < autoWeights('L1', 8).weights.bt)
  })
  test('tự động: L1 với 8 bài hợp lệ, mỗi bài trong 2–10%', () => {
    const errs = validatePolicy({ ...defaultPolicy(), preset: 'L1', auto: true }, { nCounted: 8 })
    assert.deepEqual(errs, [])
  })
})

describe('Quy chế điểm – mục 6: kiểm tra khi lưu', () => {
  test('tổng khác 100% bị từ chối', () => {
    const errs = validatePolicy({ preset: 'L1', auto: false, weights: { cc: 10, bt: 15, gk: 20, ck: 50 } }, { nCounted: 3 })
    assert.ok(errs.some(e => e.includes('100%')))
  })
  test('cuối kỳ lý thuyết dưới 50% bị từ chối', () => {
    const errs = validatePolicy({ preset: 'L1', auto: false, weights: { cc: 10, bt: 30, gk: 20, ck: 40 } }, { nCounted: 5 })
    assert.ok(errs.some(e => e.includes('Cuối kỳ')))
  })
  test('mỗi bài quá 10% bị từ chối (H1 chỉ 2 bài, BT 50%)', () => {
    const errs = validatePolicy({ preset: 'H1', auto: false, weights: w(PRESETS.H1) }, { nCounted: 2 })
    assert.ok(errs.some(e => e.includes('tối đa 10%')))
  })
  test('mỗi bài dưới 2% bị từ chối', () => {
    const errs = validatePolicy({ preset: 'L3', auto: false, weights: w(PRESETS.L3), dropLowest: 0 }, { nCounted: 8 })
    assert.ok(errs.some(e => e.includes('tối thiểu 2%')))
  })
  test('trực tuyến quá 50% bị từ chối', () => {
    const errs = validatePolicy({ preset: 'Q70', auto: false, weights: w(PRESETS.Q70), ckOnline: true }, { nCounted: 6, nOnlineCounted: 6 })
    assert.ok(errs.some(e => e.includes('trực tuyến')))
  })
  test('có trọng số bài tập nhưng chưa chọn cột nào → báo lỗi', () => {
    const errs = validatePolicy({ preset: 'L1', auto: false, weights: w(PRESETS.L1) }, { nCounted: 0 })
    assert.ok(errs.some(e => e.includes('chưa chọn cột')))
  })
  test('chế độ tự động bỏ bài thấp nhất theo số cột', () => {
    assert.equal(effectivePolicy({ preset: 'L1', auto: true, dropLowest: 'auto' }, 12).drop, 2)
  })
})

describe('Quy chế điểm – mục 5: chuyên cần', () => {
  test('cách 1: 18/20 buổi → 9,0', () => assert.equal(attendanceByRatio(18, 20), 9))
  test('cách 2: vắng KP 1, CP 2, muộn 3 → 7,75', () =>
    assert.equal(attendanceByPenalty({ unexcused: 1, excused: 2, late: 3 }), 7.75))
  test('cách 2: không âm', () => assert.equal(attendanceByPenalty({ unexcused: 20 }), 0))
  test('cách 3: 60% điểm danh 9,0 + 40% tham gia 8,0 → 8,6', () =>
    assert.equal(round1(attendanceCombined(9, 8, 40)), 8.6))
  test('lấy dữ liệu theo phương pháp của môn', () => {
    assert.equal(attendanceFromData({ method: 'ratio', sessions: 20 }, { present: 18 }), 9)
    assert.equal(attendanceFromData({ method: 'penalty', a: 1, b: 0.25, c: 0.25 }, { unexcused: 1, excused: 2, late: 3 }), 7.75)
    assert.equal(attendanceFromData({ method: 'score' }, { score: 8 }), 8)
    assert.equal(attendanceFromData({ method: 'score' }, {}), null)
  })
})

describe('Học phí và công nợ', () => {
  const subjects = [
    { id: 1, code: 'A', name: 'A', credits: 3 },
    { id: 2, code: 'B', name: 'B', credits: 4, practiceCredits: 1 },
    { id: 3, code: 'C', name: 'C', credits: 2 },
  ]
  const student = { uid: 's', subjectIds: [1, 2] }
  const cfg = { pricePerCredit: 500000, practicePricePerCredit: 700000, dueDate: '2026-11-01', reminderDays: [7, 3] }

  test('tính theo tín chỉ: 3×500k + (3×500k + 1×700k) = 3.700.000', () => {
    const s = tuitionSummary(student, subjects, cfg, {}, '2026-10-17')
    assert.equal(s.credits, 7)
    assert.equal(s.total, 3700000)
    assert.equal(s.status, 'unpaid')
  })
  test('nộp một phần và miễn giảm', () => {
    const s = tuitionSummary(student, subjects, cfg, { discount: 200000, payments: [{ amount: 1000000 }] }, '2026-10-17')
    assert.equal(s.total, 3500000); assert.equal(s.debt, 2500000); assert.equal(s.status, 'partial')
  })
  test('nộp đủ', () => {
    const s = tuitionSummary(student, subjects, cfg, { payments: [{ amount: 3700000 }] }, '2026-10-17')
    assert.equal(s.status, 'paid'); assert.equal(tuitionReminder(s, cfg), null)
  })
  test('quá hạn và nhắc đến hạn', () => {
    assert.equal(tuitionSummary(student, subjects, cfg, {}, '2026-11-05').status, 'overdue')
    const soon = tuitionSummary(student, subjects, cfg, {}, '2026-10-29')
    assert.equal(tuitionReminder(soon, cfg).level, 'soon')
    const far = tuitionSummary(student, subjects, cfg, {}, '2026-10-01')
    assert.equal(tuitionReminder(far, cfg), null)
  })
  test('chưa có đơn giá → trạng thái unset', () => {
    assert.equal(tuitionSummary(student, subjects, {}, {}).status, 'unset')
  })
  test('sinh viên chưa gán môn → 0 đồng', () => {
    assert.deepEqual(tuitionLines({ subjectIds: null }, subjects, cfg), [])
  })
})

describe('Chương trình đào tạo', () => {
  const curriculum = {
    totalCredits: 12,
    modules: [
      { id: 'm1', name: 'Bắt buộc', kind: 'required', courses: [{ code: 'A', name: 'A', credits: 3 }, { code: 'X', name: 'X', credits: 3 }] },
      { id: 'm2', name: 'Tự chọn', kind: 'elective', minCredits: 6, courses: [{ code: 'b', name: 'B', credits: 4 }, { code: 'C', name: 'C', credits: 2 }] },
    ],
  }
  const subjects = [
    { id: 1, code: 'A', credits: 3 }, { id: 2, code: 'B', credits: 4 }, { id: 3, code: 'C', credits: 3 }, { id: 9, code: 'Z', credits: 2 },
  ]
  const r = checkCurriculum(curriculum, subjects)
  test('module bắt buộc thiếu môn X', () => {
    assert.equal(r.modules[0].ok, false)
    assert.deepEqual(r.modules[0].missing.map(c => c.code), ['X'])
  })
  test('module tự chọn đủ tín chỉ (mã không phân biệt hoa thường)', () => {
    assert.equal(r.modules[1].ok, true); assert.equal(r.modules[1].offeredCredits, 7)
  })
  test('lệch số tín chỉ được phát hiện (C: CTĐT 2, đang mở 3)', () => {
    assert.equal(r.modules[1].courses.find(c => c.code === 'C').creditMismatch, true)
  })
  test('môn ngoài CTĐT: Z', () => assert.deepEqual(r.extra.map(s => s.code), ['Z']))
  test('tổng thể chưa đạt', () => assert.equal(r.ok, false))
})

describe('CTĐT – đưa môn ngoài CTĐT vào module (lỗi web thật 23/11: id module dạng số)', () => {
  const prog = { name: 'Khung', modules: [{ id: 1, name: 'Đại cương', kind: 'required', courses: [{ code: 'GEN101', name: 'Triết', credits: 3 }] },
                                          { id: 2, name: 'Cơ sở ngành', kind: 'required', courses: [] }] }
  const phy = { id: 5, code: 'phy101', name: 'Vật lý đại cương', credits: 4 }
  test('ô chọn trả chuỗi "2" vẫn đưa được vào module id số 2, môn ra khỏi danh sách ngoài CTĐT', () => {
    const { next, error, module } = addCourseToModule(prog, '2', phy)
    assert.equal(error, undefined); assert.equal(module.name, 'Cơ sở ngành')
    assert.deepEqual(next.modules[1].courses, [{ code: 'PHY101', name: 'Vật lý đại cương', credits: 4 }])
    assert.equal(prog.modules[1].courses.length, 0)                            // không sửa CTĐT gốc
    assert.deepEqual(checkCurriculum(next, [phy]).extra, [])
  })
  test('id module dạng chuỗi (CTĐT tạo trên giao diện) vẫn chạy', () => {
    const p2 = { modules: [{ id: 'm17', name: 'A', courses: [] }] }
    assert.equal(addCourseToModule(p2, 'm17', phy).next.modules[0].courses.length, 1)
  })
  test('báo lỗi thay vì lặng lẽ không làm gì: module không có, môn không mã, mã đã có trong CTĐT', () => {
    assert.match(addCourseToModule(prog, '9', phy).error, /Không tìm thấy module/)
    assert.match(addCourseToModule(prog, '1', { name: 'X' }).error, /chưa có mã/)
    assert.match(addCourseToModule(prog, '2', { code: 'gen101', name: 'Triết' }).error, /Đại cương/)
  })
})

describe('Quy chế điểm – cột do giáo viên chọn', () => {
  const quizzes = [{ id: 1, subjectId: 7, title: 'Q1' }]
  const homeworks = [{ id: 2, subjectId: 7, title: 'H2', type: 'assign' }, { id: 3, subjectId: 7, title: 'H3', type: 'assign' }, { id: 9, subjectId: 8, title: 'khác' }]
  const columns = subjectColumns(7, quizzes, homeworks)
  test('dựng cột của đúng môn, trắc nghiệm là trực tuyến', () => {
    assert.deepEqual(columns.map(c => c.key), ['q:1', 'hw:2', 'hw:3'])
    assert.equal(columns[0].online, true)
  })
  test('chưa cấu hình → mọi cột tính điểm', () => {
    assert.deepEqual(countedColumns(null, columns), { 'q:1': 1, 'hw:2': 1, 'hw:3': 1 })
  })
  test('cột không chọn → tính vào chuyên cần (điểm tham gia)', () => {
    const counted = countedColumns({ counted: { 'hw:2': 1, 'hw:3': 2 } }, columns)
    const scores = { 'hw:2': 6, 'hw:3': 9 }
    const r = evaluateStudentSubject({
      policy: { ...defaultPolicy(), preset: 'L1', auto: false, weights: { cc: 10, bt: 15, gk: 20, ck: 55 }, attendance: { method: 'score', participation: 40 } },
      columns, counted, colScore: k => scores[k] ?? null, colDone: k => k === 'q:1', cell: { att: 9, gk: 6.5, ck: 7 },
    })
    assert.equal(r.scores.bt, 8)                     // (6×1 + 9×2) / 3
    assert.equal(r.participation, 10)                // Q1 đã làm → 1/1 cột
    assert.equal(round1(r.scores.cc), 9.4)           // 0,6×9 + 0,4×10
    assert.equal(r.result.final, round1(0.10 * 9.4 + 0.15 * 8 + 0.20 * 6.5 + 0.55 * 7))
  })
})

describe('Xuất CSV và link an toàn', () => {
  test('isHttpUrl chỉ nhận http(s)', () => {
    for (const ok of ['https://x.vn/a', 'http://x.vn', 'HTTPS://X.VN', '  https://x.vn/a  ']) assert.equal(isHttpUrl(ok), true, ok)
    for (const bad of ['javascript:alert(1)', ' javascript:alert(1)', 'data:text/html,x', 'x.vn/a', 'https://x y', '', null, undefined]) assert.equal(isHttpUrl(bad), false, String(bad))
  })
  test('csvCell vô hiệu hóa công thức ở đầu ô', () => {
    assert.equal(csvCell('=HYPERLINK("http://x/","a")'), `"'=HYPERLINK(""http://x/"",""a"")"`)
    assert.equal(csvCell('@SUM(1)'), `"'@SUM(1)"`)
    assert.equal(csvCell('+1+1'), `"'+1+1"`)
    assert.equal(csvCell('-1+1'), `"'-1+1"`)
    assert.equal(csvCell(' =1+1'), `"' =1+1"`)
    assert.equal(csvCell('\t=1+1'), `"'\t=1+1"`)
  })
  test('csvCell giữ nguyên số và văn bản thường', () => {
    assert.equal(csvCell(-5), '"-5"')
    assert.equal(csvCell('3,20'), '"3,20"')
    assert.equal(csvCell('+84901234567'), '"+84901234567"')
    assert.equal(csvCell('Nguyễn A'), '"Nguyễn A"')
    assert.equal(csvCell(null), '""')
    assert.equal(csvCell(0), '"0"')
  })
  test('excelText giữ số 0 đầu khi mở bằng Excel (L47)', () => {
    assert.equal(csvCell(excelText('0901234567')), '"=""0901234567"""')
    assert.equal(csvCell(excelText(' 0901234567 ')), '"=""0901234567"""')
    assert.equal(csvCell(excelText('')), '""')
    assert.equal(csvCell(excelText(null)), '""')
    assert.equal(csvCell(excelText(undefined)), '""')
    assert.equal(csvCell(excelText('+84901234567')), '"+84901234567"')
    assert.equal(csvCell(excelText('901234567')), '"901234567"')
    assert.equal(csvCell(excelText('=HYPERLINK("http://x/")')), `"'=HYPERLINK(""http://x/"")"`)
    assert.equal(csvCell(excelText('0=1+1')), '"0=1+1"')
  })
  test('toCSV nối hàng bằng CRLF', () => {
    assert.equal(toCSV([['a', 1], ['@b', 2]]), `"a","1"\r\n"'@b","2"`)
  })
})

describe('Mở và bớt môn theo CTĐT', () => {
  const X1 = { code: 'X1', name: 'Môn X', credits: 3 }
  const program = { modules: [
    { id: 'a', kind: 'required', courses: [X1, { code: 'X2', name: 'Môn Y', credits: 2 }] },
    { id: 'b', kind: 'required', courses: [{ ...X1, code: ' x1 ' }] },
  ] }
  test('checkCurriculum giữ môn trùng theo từng module, missingCourses chỉ tính một lần', () => {
    const report = checkCurriculum(program, [])
    assert.equal(report.modules.flatMap(m => m.missing).length, 3)
    assert.deepEqual(missingCourses(report).map(c => c.code), ['X1', 'X2'])
  })
  test('missingCourses không gộp các môn chưa có mã', () => {
    const report = checkCurriculum({ modules: [{ id: 'a', kind: 'required', courses: [{ name: 'A' }, { name: 'B' }] }] }, [])
    assert.equal(missingCourses(report).length, 2)
  })
  test('subjectUsage đếm lịch học, lịch thi, deadline của đúng môn', () => {
    const data = { schedule: [{ subjectId: 1 }, { subjectId: 2 }], exams: [{ subjectId: 1 }], deadlines: [{ subjectId: 1 }] }
    assert.equal(subjectUsage(1, data), 3)
    assert.equal(subjectUsage(2, data), 1)
    assert.equal(subjectUsage(3, data), 0)
    assert.equal(subjectUsage(1), 0)
  })
  test('subjectUsageDetail (R2, R3 review PR9): đếm cả bài tập, tài liệu, đề và tài khoản được phân môn', () => {
    const data = {
      schedule: [{ subjectId: 1 }], exams: [], deadlines: [{ subjectId: 1 }, { subjectId: 2 }],
      homeworks: [{ subjectId: 2 }, { subjectId: 2 }], materials: [{ subjectId: 2 }], quizzes: [{ subjectId: 3 }],
      users: [{ subjectIds: [2, 4] }, { subjectIds: [4] }, { role: 'admin' }, { subjectIds: 'x' }],
    }
    const u2 = subjectUsageDetail(2, data)
    assert.equal(u2.total, 5)
    assert.equal(u2.text, '1 deadline, 2 bài tập, 1 tài liệu, 1 tài khoản được phân môn')
    assert.deepEqual(subjectUsageDetail(1, data).parts.map(p => p.key), ['schedule', 'deadlines'])
    assert.equal(subjectUsageDetail(3, data).text, '1 đề trắc nghiệm')
    assert.equal(subjectUsageDetail(4, data).text, '2 tài khoản được phân môn')
    assert.deepEqual(subjectUsageDetail(5, data), { total: 0, parts: [], text: '' })
    assert.equal(subjectUsage(2, data), 5)
    // môn chỉ còn bài tập, tài liệu: trước đây subjectUsage trả 0 nên trang Chương trình ĐT cho bớt
    assert.equal(subjectUsage(2, { homeworks: data.homeworks, materials: data.materials }), 3)
    // so khớp đúng kiểu như máy chủ: '2' khác 2
    assert.equal(subjectUsage('2', data), 0)
  })
})

describe('Thống kê hệ thống (trang Quản trị)', () => {
  const users = [
    { role: 'admin' }, { role: 'training' }, { role: 'finance' },
    { role: 'teacher', subjectIds: [1, 2] }, { role: 'teacher', subjectIds: [] }, { role: 'teacher' },
    { role: 'student', subjectIds: [1] }, { role: 'student', subjectIds: [] }, { role: 'student', subjectIds: [1], expiresAt: '2026-01-01' },
    { role: 'khac' },
  ]
  const s = summarizeSystem({ users, today: '2026-11-12' })
  test('đếm tài khoản theo vai trò từ danh sách thật, không dùng số tài khoản demo', () => {
    assert.equal(s.accounts.total, 10)
    assert.deepEqual(s.accounts.byRole, { admin: 1, training: 1, finance: 1, teacher: 3, student: 3 })
    assert.equal(s.accounts.staff, 3)
  })
  test('giáo viên/sinh viên chưa phân công môn (thiếu hoặc rỗng subjectIds) và tài khoản hết hạn', () => {
    assert.equal(s.accounts.teachersWithoutSubjects, 2)
    assert.equal(s.accounts.studentsWithoutSubjects, 1)
    assert.equal(s.accounts.expired, 1)
  })
  test('danh mục: môn, lịch học, lịch thi, tài liệu, bài tập', () => {
    const c = summarizeSystem({ subjects: [1, 2, 3], schedule: [1, 2], exams: [1], materials: [1, 2, 3, 4], homeworks: [1] }).catalog
    assert.deepEqual([c.subjects, c.schedule, c.exams, c.materials, c.homeworks], [3, 2, 1, 4, 1])
  })
  test('đề trắc nghiệm theo trạng thái; đề cũ chưa có trạng thái coi là đang mở', () => {
    const q = summarizeSystem({ quizzes: [{ status: 'active' }, {}, { status: 'closed' }, { status: 'draft' }, { status: 'draft' }] }).catalog.quizzes
    assert.deepEqual(q, { total: 5, active: 2, closed: 1, draft: 2 })
  })
  test('deadline xong / quá hạn so với ngày hôm nay', () => {
    const d = summarizeSystem({ today: '2026-11-12', deadlines: [
      { status: 'completed', dueDate: '2026-01-01' }, { status: 'pending', dueDate: '2026-11-11' },
      { status: 'pending', dueDate: '2026-11-12' }, { status: 'in_progress', dueDate: '2026-12-01' }, { status: 'pending' },
    ] }).catalog.deadlines
    assert.deepEqual(d, { total: 5, done: 1, overdue: 1 })
  })
  test('lượt làm và điểm TB trắc nghiệm lấy từ nhật ký hoạt động; bỏ qua sự kiện khác', () => {
    const q = summarizeSystem({ activities: [
      { events: [{ type: 'quiz', score: 8 }, { type: 'material' }, { type: 'quiz', score: 7 }] },
      { events: [{ type: 'quiz', score: 6.5 }, { type: 'homework', score: 10 }] }, {},
    ] }).quiz
    assert.equal(q.attempts, 3)
    assert.equal(q.avgScore, 7.2)
  })
  test('không có dữ liệu → 0 và điểm TB là null (không phải NaN)', () => {
    const e = summarizeSystem()
    assert.equal(e.accounts.total, 0)
    assert.equal(e.quiz.avgScore, null)
    assert.equal(e.catalog.deadlines.overdue, 0)
  })
})

describe('Phạm vi theo lớp học phần (cùng môn, nhiều lớp, nhiều giáo viên)', () => {
  // Môn 1 mở ở 3 lớp; GV A dạy lớp a1 và b1 (môn 1) + môn 2 ở lớp a1; GV B dạy lớp c1 (môn 1)
  const sched = [
    { id: 1, subjectId: 1, classId: 'a1' }, { id: 2, subjectId: 1, classId: 'b1' }, { id: 3, subjectId: 1, classId: 'c1' },
    { id: 4, subjectId: 2, classId: 'a1' }, { id: 5, subjectId: 2, classId: 'b1' }, { id: 6, subjectId: 3, classId: 'a1' },
    { id: 7, subjectId: 1 },                                   // mục chung của môn, không thuộc lớp nào
  ]
  const gvA = { role: 'teacher', subjectIds: [1, 2], sections: [{ classId: 'a1', subjectId: 1 }, { classId: 'b1', subjectId: 1 }, { classId: 'a1', subjectId: 2 }] }
  const ids = (xs) => xs.map(x => x.id)

  test('giáo viên chỉ thấy lịch của lớp học phần mình dạy, không thấy lớp khác cùng môn', () => {
    assert.deepEqual(ids(scopeByClass(gvA, sched)), [1, 2, 4, 7])        // không có 3 (lớp c1), 5 (môn 2 lớp b1), 6 (môn 3)
  })
  test('hai giáo viên cùng môn thấy hai tập lịch khác nhau', () => {
    const gvB = { role: 'teacher', subjectIds: [1], sections: [{ classId: 'c1', subjectId: 1 }] }
    assert.deepEqual(ids(scopeByClass(gvB, sched)), [3, 7])
  })
  test('giáo viên chưa được phân công môn trong kỳ thì không thấy gì (trừ mục chung của môn khác không có)', () => {
    const gvC = { role: 'teacher', subjectIds: [], sections: [] }
    assert.deepEqual(scopeByClass(gvC, sched), [])
  })
  test('Admin bỏ một môn khỏi hồ sơ thì các lớp của môn đó cũng biến mất', () => {
    const t = { ...gvA, subjectIds: [2] }
    assert.deepEqual(teacherSections(t).map(s => s.subjectId), [2])
    assert.deepEqual(ids(scopeByClass(t, sched)), [4])
  })
  test('hồ sơ giáo viên cũ (không có sections) vẫn lọc theo môn như trước', () => {
    const old = { role: 'teacher', subjectIds: [1] }
    assert.equal(teacherSections(old), null)
    assert.deepEqual(ids(scopeByClass(old, sched)), [1, 2, 3, 7])
  })
  test('sinh viên chỉ thấy lịch lớp mình (và mục chung của môn)', () => {
    const sv = { role: 'student', subjectIds: [1, 2], classId: 'b1' }
    assert.deepEqual(ids(scopeByClass(sv, sched)), [2, 5, 7])
  })
  test('sinh viên hồ sơ cũ (không có classId) thấy theo môn', () => {
    assert.deepEqual(ids(scopeByClass({ role: 'student', subjectIds: [1] }, sched)), [1, 2, 3, 7])
  })
  test('admin, đào tạo, tài chính thấy tất cả; subjectIds null = tất cả', () => {
    for (const role of ['admin', 'training', 'finance']) assert.equal(scopeByClass({ role, subjectIds: [9] }, sched).length, 7)
    assert.equal(scopeBySubject({ role: 'teacher', subjectIds: null }, sched).length, 7)
    assert.equal(scopeBySubject(null, sched).length, 7)
  })
  test('studentInScope: giáo viên chỉ có sinh viên của lớp học phần mình dạy', () => {
    const svA = { role: 'student', classId: 'a1', subjectIds: [1, 2] }
    const svC = { role: 'student', classId: 'c1', subjectIds: [1] }     // cùng môn 1 nhưng lớp khác
    const svA3 = { role: 'student', classId: 'a1', subjectIds: [3] }    // cùng lớp nhưng môn GV không dạy
    assert.equal(studentInScope(gvA, svA), true)
    assert.equal(studentInScope(gvA, svC), false)
    assert.equal(studentInScope(gvA, svA3), false)
    assert.equal(studentInScope({ role: 'admin' }, svC), true)
    assert.equal(studentInScope(gvA, { role: 'teacher' }), false)
  })
  test('studentInScope: hồ sơ cũ dùng giao môn như trước', () => {
    assert.equal(studentInScope({ role: 'teacher', subjectIds: [1] }, { role: 'student', subjectIds: [1, 5] }), true)
    assert.equal(studentInScope({ role: 'teacher', subjectIds: [1] }, { role: 'student', subjectIds: [5] }), false)
    assert.equal(studentInScope({ role: 'teacher', subjectIds: [1] }, { role: 'student' }), false)
  })
  test('danh mục lớp và các lớp được chọn khi xếp lịch', () => {
    const users = [
      { role: 'student', classId: 'a1', className: 'A1', semesterNo: 1, subjectIds: [1, 2] },
      { role: 'student', classId: 'a1', className: 'A1', semesterNo: 1, subjectIds: [1, 2] },
      { role: 'student', classId: 'c1', className: 'C1', semesterNo: 2, subjectIds: [1] },
      { role: 'teacher' },
    ]
    assert.equal(classCatalog(users).size, 2)
    assert.deepEqual(classOptionsForSubject(gvA, users, 1).map(c => c.id), ['a1', 'b1'])        // lớp GV dạy môn 1
    assert.deepEqual(classOptionsForSubject({ role: 'admin' }, users, 1).map(c => c.id), ['a1', 'c1'])
    assert.deepEqual(classOptionsForSubject({ role: 'admin' }, users, 2).map(c => c.id), ['a1'])
  })
  test('các lớp trong danh sách lịch và các học kỳ của môn', () => {
    assert.deepEqual(classesInItems(sched).map(c => c.id), ['a1', 'b1', 'c1'])
    assert.deepEqual(semestersOf([{ hocKy: 3 }, { hocKy: 1 }, { hocKy: 3 }, {}]), [1, 3])
  })
  test('thẻ môn học: sinh viên chỉ thấy giáo viên dạy lớp mình; giáo viên thấy mình và người dạy chung lớp; Admin thấy tất cả', () => {
    const entries = [{ uid: 'A', name: 'A', classIds: ['a1', 'b1'] }, { uid: 'B', name: 'B', classIds: ['c1'] }, { uid: 'O', name: 'Cũ', classIds: [] }]
    const names = (xs) => xs.map(t => t.uid).sort().join('')
    assert.equal(names(visibleTeachers({ role: 'student', classId: 'c1' }, 1, entries)), 'BO')
    assert.equal(names(visibleTeachers({ role: 'student', classId: 'a1' }, 1, entries)), 'AO')
    assert.equal(names(visibleTeachers({ role: 'student' }, 1, entries)), 'ABO')                  // hồ sơ cũ: không biết lớp
    assert.equal(names(visibleTeachers({ ...gvA, uid: 'A' }, 1, entries)), 'AO')                  // B dạy lớp khác nên không hiện
    assert.equal(names(visibleTeachers({ role: 'admin' }, 1, entries)), 'ABO')
  })
  test('sắp xếp môn theo học kỳ, rồi mã môn; môn chưa có học kỳ xếp cuối', () => {
    const out = sortBySemester([{ code: 'B', hocKy: 2 }, { code: 'X' }, { code: 'A', hocKy: 2 }, { code: 'Z', hocKy: 1 }])
    assert.deepEqual(out.map(s => s.code), ['Z', 'A', 'B', 'X'])
  })
  test('học kỳ theo năm học: vị trí 1..8 của khung → "Năm N – Học kỳ 1/2"', () => {
    assert.deepEqual([1, 2, 3, 4, 7, 8].map(termLabel), ['Năm 1 – Học kỳ 1', 'Năm 1 – Học kỳ 2', 'Năm 2 – Học kỳ 1', 'Năm 2 – Học kỳ 2', 'Năm 4 – Học kỳ 1', 'Năm 4 – Học kỳ 2'])
    assert.equal(termLabel(0), '')
    assert.equal(termLabel(undefined), '')
    assert.deepEqual([1, 2, 5, 8].map(yearOfStudy), [1, 1, 3, 4])
    assert.deepEqual([1, 2, 5, 8].map(termOfYear), [1, 2, 1, 2])
    assert.equal(semesterLabel({ hocKy: 3 }), 'Năm 2 · HK1')
    assert.equal(semesterLabel({}), '')
  })
  test('sinh viên lưu theo khóa + năm học: năm thứ và vị trí trong khung suy ra, không lưu "kỳ số mấy"', () => {
    assert.equal(studyYear('2023-2027', '2026-2027'), 4)
    assert.equal(studyYear('2026-2030', '2026-2027'), 1)
    assert.equal(studyYear('2024–2028', '2026–2027'), 3)         // chấp nhận gạch ngang dài
    assert.equal(studyYear('2023-2027', '2022-2023'), 0)         // năm học trước khi nhập học
    assert.equal(studyYear('2023-2027', '2031-2032'), 0)         // quá 8 năm
    assert.equal(studyYear(undefined, '2026-2027'), 0)
    assert.equal(studyYear('2023-2027', null), 0)
    assert.equal(khungPosition(4, 1), 7)                         // năm 4, học kỳ 1 → HK7 của khung
    assert.equal(khungPosition(1, 1), 1)
    assert.equal(khungPosition(2, 2), 4)
    assert.equal(khungPosition(0, 1), 0)
    assert.equal(khungPosition(3, 3), 0)
  })
  test('danh mục lớp: lớp theo khóa, năm thứ suy ra từ khóa và năm học', () => {
    const cat = classCatalog([
      { role: 'student', classId: 'CNTT23-01', className: 'CNTT23-01', cohort: '2023-2027', namHoc: '2026-2027', hocKy: 1, subjectIds: [1] },
      { role: 'student', classId: 'CNTT26-01', className: 'CNTT26-01', cohort: '2026-2030', namHoc: '2026-2027', hocKy: 1, subjectIds: [2] },
    ])
    assert.equal(cat.get('CNTT23-01').cohort, '2023-2027')
    assert.equal(cat.get('CNTT23-01').namThu, 4)
    assert.equal(cat.get('CNTT26-01').namThu, 1)
    assert.equal(classOptionsForSubject({ role: 'admin' }, [{ role: 'student', classId: 'x', cohort: '2024-2028', subjectIds: [9] }], 9)[0].cohort, '2024-2028')
  })
  test('danh sách môn học lọc theo `id` (không phải `subjectId`): giáo viên thấy đúng các môn được phân công', () => {
    const subjects = [{ id: 1, name: 'A' }, { id: 2, name: 'B' }, { id: 3, name: 'C' }]
    assert.deepEqual(scopeSubjects({ role: 'teacher', subjectIds: [1, 3] }, subjects).map(s => s.id), [1, 3])
    assert.deepEqual(scopeSubjects({ role: 'teacher', subjectIds: [] }, subjects), [])
    assert.equal(scopeSubjects({ role: 'teacher', subjectIds: null }, subjects).length, 3)
    assert.equal(scopeSubjects({ role: 'admin', subjectIds: [1] }, subjects).length, 3)
    assert.equal(scopeSubjects(null, subjects).length, 3)
  })
})

describe('Điểm trắc nghiệm chính thức cho Bảng điểm và Báo cáo lớp (quizResults)', () => {
  const res = (uid, quizId, score, extra = {}) => ({ uid, name: 'Tên ' + uid, username: uid, quizId, subjectId: 1, score, correct: 2, total: 3, submittedAt: '2026-11-12T08:30:00Z', ...extra })

  test('resultToEvent: chuyển một kết quả thành sự kiện quiz, ngày lấy từ submittedAt', () => {
    assert.deepEqual(resultToEvent(res('u1', 7, 6.7)),
      { type: 'quiz', at: '2026-11-12', subjectId: 1, refId: 7, refTitle: '', score: 6.7, total: 3, correct: 2, official: true })
  })
  test('sự kiện quiz trong nhật ký bị thay bằng kết quả chính thức, không cộng dồn', () => {
    const acts = [{ uid: 'u1', events: [{ type: 'quiz', subjectId: 1, refId: 7, score: 10 }, { type: 'homework', subjectId: 1, refId: 3 }] }]
    const out = applyQuizResults(acts, [res('u1', 7, 6.7)])
    const quiz = out[0].events.filter(e => e.type === 'quiz')
    assert.equal(quiz.length, 1)
    assert.equal(quiz[0].score, 6.7)          // không còn điểm 10 do nhật ký (có thể bị sửa/cắt)
  })
  test('sự kiện loại khác (homework, material) được giữ nguyên', () => {
    const acts = [{ uid: 'u1', events: [{ type: 'homework', refId: 3 }, { type: 'material', refId: 4 }] }]
    const out = applyQuizResults(acts, [res('u1', 7, 8)])
    assert.deepEqual(out[0].events.map(e => e.type).sort(), ['homework', 'material', 'quiz'])
  })
  test('không có kết quả: sự kiện quiz trong nhật ký không còn được tính là điểm', () => {
    const acts = [{ uid: 'u1', events: [{ type: 'quiz', refId: 7, score: 10 }, { type: 'material' }] }]
    assert.deepEqual(applyQuizResults(acts, [])[0].events, [{ type: 'material' }])
  })
  test('sinh viên có kết quả nhưng chưa có bản ghi nhật ký vẫn xuất hiện, kèm tên', () => {
    const out = applyQuizResults([], [res('u9', 7, 9)])
    assert.equal(out.length, 1)
    assert.equal(out[0].uid, 'u9'); assert.equal(out[0].name, 'Tên u9')
    assert.equal(out[0].events[0].score, 9)
  })
  test('nhiều đề của cùng một sinh viên; không sửa dữ liệu đầu vào', () => {
    const acts = [{ uid: 'u1', events: [{ type: 'quiz', refId: 1, score: 1 }] }]
    const copy = JSON.stringify(acts)
    const out = applyQuizResults(acts, [res('u1', 1, 5), res('u1', 2, 7)])
    assert.deepEqual(out[0].events.map(e => [e.refId, e.score]), [[1, 5], [2, 7]])
    assert.equal(JSON.stringify(acts), copy)
  })
  test('đầu vào lạ (null, thiếu uid) không làm hỏng kết quả', () => {
    assert.deepEqual(applyQuizResults(null, null), [])
    assert.deepEqual(applyQuizResults([{ uid: 'u1' }], [null, { quizId: 1 }]), [{ uid: 'u1', events: [] }])
  })
  test('nhiều lần làm bài trong nhật ký (10, 9): mỗi (sinh viên, đề) chỉ còn một điểm, đúng điểm chính thức', () => {
    const acts = [{ uid: 'u2', events: [{ type: 'quiz', subjectId: 1, refId: 101, score: 10 }, { type: 'quiz', subjectId: 1, refId: 101, score: 9 }] }]
    const quiz = applyQuizResults(acts, [res('u2', 101, 6.7)])[0].events.filter(e => e.type === 'quiz')
    // Bảng điểm lấy sự kiện cuối, Báo cáo lớp lấy bản mới nhất theo đề: chỉ còn một sự kiện nên hai màn hình cùng ra 6.7
    assert.deepEqual(quiz.map(e => [e.refId, e.score]), [[101, 6.7]])
  })
  test('sinh viên chưa làm bài: không có sự kiện quiz nào (hai màn hình hiện "Chưa làm" / "—")', () => {
    const acts = [{ uid: 'u3', events: [{ type: 'material', subjectId: 1, refId: 1 }] }]
    const out = applyQuizResults(acts, [res('u1', 101, 10)])
    assert.equal(out.find(a => a.uid === 'u3').events.filter(e => e.type === 'quiz').length, 0)
  })
})

describe('Tải điểm chính thức cho Bảng điểm và Báo cáo lớp (loadOfficialActivities)', () => {
  const acts = [{ uid: 'u1', events: [{ type: 'quiz', subjectId: 1, refId: 101, score: 9 }, { type: 'material', refId: 1 }] }]
  const ok = (v) => () => Promise.resolve(v)
  const fail = (code, message = 'lỗi') => () => Promise.reject(Object.assign(new Error(message), code ? { code } : {}))
  const official = [{ uid: 'u1', quizId: 101, subjectId: 1, score: 6.7, correct: 2, total: 3, submittedAt: '2026-11-19T03:00:00Z' }]

  test('máy chủ trả kết quả: điểm trong nhật ký bị thay bằng điểm chính thức', async () => {
    const out = await loadOfficialActivities(ok(acts), ok(official))
    assert.deepEqual(out[0].events.filter(e => e.type === 'quiz').map(e => e.score), [6.7])
  })
  test('không có quizResults nào (danh sách rỗng): không còn điểm trắc nghiệm, sự kiện khác giữ nguyên', async () => {
    const out = await loadOfficialActivities(ok(acts), ok([]))
    assert.deepEqual(out[0].events, [{ type: 'material', refId: 1 }])
  })
  test('máy chủ bản cũ chưa có endpoint (404): dùng lại nhật ký như trước', async () => {
    assert.equal(await loadOfficialActivities(ok(acts), fail('not-found')), acts)
    assert.equal(await loadOfficialActivities(ok(acts), fail('http-404')), acts)
  })
  test('lỗi máy chủ 500: báo lỗi, không lặng lẽ hiện điểm 9 trong nhật ký', async () => {
    await assert.rejects(loadOfficialActivities(ok(acts), fail('internal', 'Lỗi máy chủ (500)')), /500/)
    await assert.rejects(loadOfficialActivities(ok(acts), fail('http-502')))
  })
  test('mất mạng hoặc hết phiên: báo lỗi', async () => {
    await assert.rejects(loadOfficialActivities(ok(acts), () => Promise.reject(new TypeError('Failed to fetch'))), TypeError)
    await assert.rejects(loadOfficialActivities(ok(acts), fail('unauthenticated')))
  })
  test('isMissingEndpoint chỉ nhận 404', () => {
    assert.equal(isMissingEndpoint({ code: 'not-found' }), true)
    assert.equal(isMissingEndpoint({ code: 'http-404' }), true)
    assert.equal(isMissingEndpoint({ code: 'internal' }), false)
    assert.equal(isMissingEndpoint(new TypeError('x')), false)
    assert.equal(isMissingEndpoint(null), false)
  })
})

describe('Học phần mở theo năm học của từng khóa', () => {
  const mk = (id, code, khoa, namHoc, ky, extra = {}) => ({ id, code, name: 'Môn ' + code, khoa, namHoc, ky, ...extra })
  const subjects = [
    mk(1, 'IT101', '2026-2030', '2026-2027', 1), mk(2, 'IT101', '2025-2029', '2025-2026', 1), mk(3, 'IT101', '2024-2028', '2024-2025', 1),
    mk(4, 'IT103', '2025-2029', '2025-2026', 2), mk(5, 'IT201', '2025-2029', '2026-2027', 1), { id: 6, code: 'OLD1', name: 'Môn cũ' },
  ]
  test('học kỳ hiện tại theo ngày: HK1 từ tháng 8 đến tháng 1, HK2 từ tháng 2 đến tháng 7', () => {
    const t = (y, m, d) => currentTerm(new Date(y, m - 1, d))
    assert.deepEqual(t(2026, 11, 14), { start: 2026, ky: 1, namHoc: '2026-2027' })
    assert.deepEqual(t(2026, 8, 1), { start: 2026, ky: 1, namHoc: '2026-2027' })
    assert.deepEqual(t(2027, 1, 20), { start: 2026, ky: 1, namHoc: '2026-2027' })
    assert.deepEqual(t(2027, 2, 1), { start: 2026, ky: 2, namHoc: '2026-2027' })
    assert.deepEqual(t(2027, 7, 31), { start: 2026, ky: 2, namHoc: '2026-2027' })
  })
  test('cùng mã môn mở ở nhiều năm được phân biệt bằng nhãn năm học', () => {
    assert.equal(offeringTitle(subjects[0]), 'Môn IT101 · HK1 2026-2027')
    assert.equal(offeringTitle(subjects[2]), 'Môn IT101 · HK1 2024-2025')
    assert.equal(offeringTitle({ name: 'Môn cũ' }), 'Môn cũ')
    assert.equal(semLabel2(subjects[1]), 'HK1 · 2025-2026')
    assert.equal(semLabel2({ hocKy: 3 }), 'Năm 2 · HK1')
  })
  test('lọc lịch theo học kỳ: lấy từ chính mục, hoặc từ học phần; dữ liệu cũ chưa gắn năm học luôn hiện', () => {
    const byId = new Map(subjects.map(s => [s.id, s]))
    const of = (id) => byId.get(id)
    const items = [{ id: 'a', subjectId: 1, namHoc: '2026-2027', ky: 1 }, { id: 'b', subjectId: 2 }, { id: 'c', subjectId: 3, namHoc: '2024-2025', ky: 1 }, { id: 'd', subjectId: 6 }]
    const cur = termKey({ namHoc: '2026-2027', ky: 1 })
    assert.deepEqual(items.filter(x => inTerm(x, cur, of)).map(x => x.id), ['a', 'd'])           // b thuộc 2025-2026 theo học phần
    assert.deepEqual(items.filter(x => inTerm(x, '', of)).length, 4)                               // '' = tất cả học kỳ
    assert.deepEqual(items.filter(x => inKhoa(x, '2025-2029', of)).map(x => x.id), ['b', 'd'])     // c (khóa 2024) và a (2026) bị loại; d không rõ khóa
  })
  test('danh sách khóa và học kỳ: mới nhất trước, đánh dấu học kỳ hiện tại, mặc định chỉ học kỳ hiện tại', () => {
    const cur = { start: 2026, ky: 1, namHoc: '2026-2027' }
    assert.deepEqual(khoaChoices(subjects), ['2026-2030', '2025-2029', '2024-2028'])
    const tc = termChoices(subjects, cur)
    assert.deepEqual(tc.map(t => t.key), ['2026-2027|1', '2025-2026|2', '2025-2026|1', '2024-2025|1'])
    assert.deepEqual(tc.filter(t => t.current).map(t => t.label), ['Học kỳ 1 · Năm học 2026-2027 (hiện tại)'])
    assert.equal(defaultTermSel(subjects, cur), '2026-2027|1')
    assert.equal(defaultTermSel([mk(9, 'X', '2020-2024', '2020-2021', 1)], cur), '')            // không có dữ liệu học kỳ hiện tại → hiện tất cả
  })
  test('nhóm học phần theo khóa rồi theo học kỳ; khóa mới trước, học kỳ theo thời gian, dữ liệu cũ ở cuối', () => {
    const g = groupOfferings(subjects, { start: 2026, ky: 1, namHoc: '2026-2027' })
    assert.deepEqual(g.map(x => x.khoa), ['2026-2030', '2025-2029', '2024-2028', ''])
    const k25 = g.find(x => x.khoa === '2025-2029')
    assert.deepEqual(k25.terms.map(t => t.key), ['2025-2026|1', '2025-2026|2', '2026-2027|1'])
    assert.deepEqual(k25.terms.map(t => t.namThu), [1, 1, 2])                                     // khóa 2025: năm học 2025-2026 là năm 1, 2026-2027 là năm 2
    assert.deepEqual(k25.terms.map(t => t.current), [false, false, true])
    assert.equal(groupTitle('2025-2029', k25.terms[2]), 'Khóa 2025-2029 · Năm 2 · Học kỳ 1 (2026-2027)')
    assert.equal(groupTitle('', g[3].terms[0]), 'Chưa gắn khóa / học kỳ')
  })
  test('chương trình đào tạo: nhiều lần mở cùng mã môn đều thuộc CTĐT, không bị tính là môn ngoài chương trình', () => {
    const prog = { totalCredits: 6, modules: [{ id: 1, name: 'Cơ sở', kind: 'required', courses: [{ code: 'IT101', name: 'A', credits: 3 }, { code: 'IT103', name: 'B', credits: 3 }] }] }
    const subs = [{ id: 1, code: 'IT101', credits: 3, namHoc: '2024-2025', ky: 1 }, { id: 2, code: 'IT101', credits: 3, namHoc: '2026-2027', ky: 1 },
                  { id: 3, code: 'it103', credits: 3, namHoc: '2025-2026', ky: 2 }, { id: 4, code: 'ZZZ', credits: 2 }]
    const r = checkCurriculum(prog, subs)
    assert.deepEqual(r.extra.map(s => s.id), [4])                          // chỉ ZZZ là ngoài chương trình
    assert.equal(r.modules[0].courses[0].subject.id, 2)                    // đại diện = lần mở mới nhất
    assert.equal(r.ok, true)
  })
  test('thống kê học phần mở theo năm và theo khóa; cảnh báo học phần chưa có giáo viên hoặc quá 3 giáo viên', () => {
    const subs = [
      { id: 1, khoa: '2026-2030', namHoc: '2026-2027', ky: 1, trangThai: 'dang-hoc' }, { id: 2, khoa: '2026-2030', namHoc: '2026-2027', ky: 1, trangThai: 'dang-hoc' },
      { id: 3, khoa: '2025-2029', namHoc: '2026-2027', ky: 1, trangThai: 'dang-hoc' }, { id: 4, khoa: '2025-2029', namHoc: '2025-2026', ky: 2, trangThai: 'da-ket-thuc' },
      { id: 5, khoa: '2025-2029', namHoc: '2027-2028', ky: 1, trangThai: 'ke-hoach' }, { id: 9 },
    ]
    const users = [
      ...[1, 2, 3, 4].map(i => ({ role: 'teacher', subjectIds: [1] })),                       // học phần 1 có 4 giáo viên (vượt trần)
      { role: 'teacher', subjectIds: [3] },
      { role: 'student', cohort: '2026-2030', classId: 'A', namHoc: '2026-2027' }, { role: 'student', cohort: '2026-2030', classId: 'A', namHoc: '2026-2027' },
      { role: 'student', cohort: '2026-2030', classId: 'B', namHoc: '2026-2027' }, { role: 'student', cohort: '2025-2029', classId: 'C', namHoc: '2026-2027' },
    ]
    const r = summarizeSystem({ subjects: subs, users, today: '2026-11-14' })
    assert.deepEqual(r.offerings, { total: 5, now: 3, ended: 1, planned: 1, nowWithoutTeacher: 1, overLimit: 1 })   // học phần 2 đang học nhưng chưa có giáo viên
    assert.deepEqual(r.cohorts.map(c => [c.khoa, c.students, c.classes, c.namThu, c.offeringsNow]), [['2026-2030', 3, 2, 1, 2], ['2025-2029', 1, 1, 2, 1]])
  })
})

describe('Bảng 16 tiết và tuần thật', () => {
  test('16 tiết đúng mốc giờ nhà trường công bố (tiết 45 phút; nghỉ giữa tiết 3–4, 6–7, 9–10, 12–13)', () => {
    assert.equal(Object.keys(TIET).length, 16)
    assert.deepEqual(TIET[1], ['07:30', '08:15']); assert.deepEqual(TIET[6], ['11:30', '12:15']); assert.deepEqual(TIET[7], ['12:45', '13:30'])
    assert.deepEqual(TIET[12], ['16:45', '17:30']); assert.deepEqual(TIET[13], ['18:00', '18:45']); assert.deepEqual(TIET[16], ['20:15', '21:00'])
    const mins = (t) => { const [h, m] = t.split(':').map(Number); return h * 60 + m }
    for (let n = 1; n <= 16; n++) assert.equal(mins(TIET[n][1]) - mins(TIET[n][0]), 45, `tiết ${n}`)
    assert.deepEqual(SESSIONS, { sang: [1, 6], chieu: [7, 12], toi: [13, 16] })
    assert.deepEqual([1, 6, 7, 12, 13, 16].map(sessionOfTiet), ['sang', 'sang', 'chieu', 'chieu', 'toi', 'toi'])
  })
  test('khối tiết phải nằm gọn trong một buổi (không bắc qua nghỉ trưa, nghỉ chiều)', () => {
    assert.equal(blockFits(4, 3), true); assert.equal(blockFits(5, 3), false)        // tiết 5–7 bắc qua giờ nghỉ trưa
    assert.equal(blockFits(13, 4), true); assert.equal(blockFits(15, 3), false)      // tiết 15–17 vượt tiết 16
    assert.equal(blockFits(11, 3), false); assert.equal(blockFits(0, 2), false)
    assert.deepEqual(blockTime(4, 3), { start: '10:00', end: '12:15' })
    assert.deepEqual(blockTime(13, 4), { start: '18:00', end: '21:00' })
    assert.equal(blockTime(5, 3), null)
    assert.deepEqual(blockStarts(3), [1, 2, 3, 4, 7, 8, 9, 10, 13, 14])               // khối 3 tiết: sáng 1–4, chiều 7–10, tối 13–14
    assert.deepEqual(blockStarts(4), [1, 2, 3, 7, 8, 9, 13])                          // khối 4 tiết: sáng 1–3, chiều 7–9, tối 13
  })
  test('suy khối tiết từ giờ (dữ liệu cũ) và ghi nhãn "Tiết a–b"', () => {
    assert.deepEqual(tietRangeOf('10:00', '12:15'), { from: 4, to: 6 })
    assert.equal(tietRangeOf('07:00', '09:30'), null)                                  // giờ cũ không khớp bảng
    assert.equal(tietLabel({ start: '07:30', end: '09:45' }), 'Tiết 1–3')
    assert.equal(tietLabel({ tietStart: 13, tietEnd: 16, start: '18:00', end: '21:00' }), 'Tiết 13–16')
    assert.equal(tietLabel({ start: '07:30', end: '08:15' }), 'Tiết 1')
    assert.equal(tietLabel({ start: '07:00', end: '09:30' }), '')
  })
  test('tuần bắt đầu từ Thứ Hai: 17/11/2026 là Thứ Ba → tuần 16/11 – 22/11', () => {
    assert.equal(tkbDay('2026-11-17'), 3); assert.equal(tkbDay('2026-11-22'), 8); assert.equal(tkbDay('2026-11-16'), 2)
    assert.equal(mondayOf('2026-11-17'), '2026-11-16'); assert.equal(mondayOf('2026-11-16'), '2026-11-16'); assert.equal(mondayOf('2026-11-22'), '2026-11-16')
    assert.deepEqual(weekDates('2026-11-16').map(d => d.iso), ['2026-11-16', '2026-11-17', '2026-11-18', '2026-11-19', '2026-11-20', '2026-11-21', '2026-11-22'])
    assert.deepEqual(weekDates('2026-11-16').map(d => d.day), [2, 3, 4, 5, 6, 7, 8])
    assert.equal(addDays('2026-12-30', 3), '2027-01-02'); assert.equal(addDays('2027-03-01', -1), '2027-02-28')   // qua năm, qua tháng
    assert.equal(weekRangeLabel('2026-11-16'), '16/11 – 22/11/2026'); assert.equal(weekRangeLabel('2026-12-28'), '28/12 – 03/01/2027')
  })
  test('buổi học chỉ diễn ra trong khoảng ngày của học kỳ và đúng thứ', () => {
    const c = { day: 3, startDate: '2026-09-07', endDate: '2026-12-20' }
    assert.equal(classOnDate(c, '2026-11-17'), true)         // Thứ Ba trong học kỳ
    assert.equal(classOnDate(c, '2026-11-18'), false)        // Thứ Tư
    assert.equal(classOnDate(c, '2026-12-22'), false)        // Thứ Ba nhưng đã hết học kỳ
    assert.equal(classOnDate(c, '2026-09-01'), false)        // Thứ Ba nhưng chưa bắt đầu
    assert.equal(classOnDate({ day: 3 }, '2027-05-04'), true) // dữ liệu cũ không có ngày: lặp mọi tuần
  })
  test('tuần thứ mấy của học kỳ (tuần chứa ngày bắt đầu là tuần 1)', () => {
    assert.equal(termWeekNumber('2026-09-07', '2026-12-20', '2026-09-07'), 1)
    assert.equal(termWeekNumber('2026-09-07', '2026-12-20', '2026-09-13'), 1)
    assert.equal(termWeekNumber('2026-09-07', '2026-12-20', '2026-09-14'), 2)
    assert.equal(termWeekNumber('2026-09-07', '2026-12-20', '2026-11-17'), 11)
    assert.equal(termWeekNumber('2026-09-07', '2026-12-20', '2026-12-20'), 15)
    assert.equal(termWeekNumber('2026-09-07', '2026-12-20', '2026-12-28'), null)   // đã sang kỳ thi/nghỉ
    assert.equal(termWeekNumber('2026-09-07', '2026-12-20', '2026-08-31'), null)
    assert.equal(termWeekNumber(undefined, undefined, '2026-11-17'), null)
  })
})

describe('Môn hướng dẫn: thực tập, đồ án, khóa luận', () => {
  test('nhận ra theo dấu kieuHoc, hoặc theo tên với dữ liệu cũ chưa có dấu', () => {
    assert.equal(isGuidedSubject({ kieuHoc: 'huong-dan', name: 'Môn gì đó' }), true)
    for (const name of ['Thực tập doanh nghiệp', 'Khóa luận tốt nghiệp / Đồ án tốt nghiệp', 'Đồ án chuyên ngành']) assert.equal(isGuidedSubject({ name }), true, name)
    for (const name of ['Cơ sở dữ liệu', 'Phát triển ứng dụng Web', 'Kỹ năng làm việc nhóm']) assert.equal(isGuidedSubject({ name }), false, name)
    assert.equal(isGuidedSubject({ kieuHoc: 'lop-hoc', name: 'Đồ án nhỏ' }), false)       // dấu rõ ràng thắng tên
    assert.equal(isGuidedSubject(null), false)
  })
  test('quy chế điểm: không có bộ trọng số, điểm môn = điểm do giáo viên hướng dẫn nhập (không phụ thuộc chuyên cần, bài tập, giữa kỳ)', () => {
    const pol = defaultPolicy({ kieuHoc: 'huong-dan', credits: 8 })
    assert.equal(pol.guided, true)
    assert.deepEqual(pol.weights, { cc: 0, bt: 0, gk: 0, ck: 100 })
    assert.deepEqual(validatePolicy(pol, { nCounted: 0 }), [])
    assert.equal(subjectScore(effectivePolicy(pol, 0), { cc: null, bt: null, gk: null, ck: 8.5 }).final, 8.5)
    assert.deepEqual(subjectScore(effectivePolicy(pol, 0), { cc: 10, bt: 10, gk: 10, ck: null }).missing, ['ck'])   // chưa nhập điểm hướng dẫn thì chưa có điểm môn
    assert.equal(subjectScore(effectivePolicy(pol, 0), { cc: 0, bt: 0, gk: 0, ck: 7 }).final, 7)
  })
  test('môn thường không bị ảnh hưởng: vẫn tính theo bộ trọng số L1', () => {
    const pol = defaultPolicy({ name: 'Cơ sở dữ liệu', credits: 4 })
    assert.equal(pol.guided, undefined)
    assert.equal(pol.preset, 'L1')
    assert.deepEqual(validatePolicy(pol, { nCounted: 5 }).filter(e => e.includes('Tổng trọng số')), [])
  })
})

describe('Nhãn lịch theo vai trò', () => {
  test('sinh viên: lịch học và lịch thi; giáo viên: lịch giảng dạy và lịch thi', () => {
    const sv = scheduleText('student'), gv = scheduleText('teacher')
    assert.equal(sv.nav, 'Lịch học & Lịch thi')
    assert.equal(gv.nav, 'Lịch giảng dạy & Lịch thi')
    assert.equal(sv.weekTab, 'Lịch học')
    assert.equal(gv.weekTab, 'Lịch giảng dạy')
    assert.equal(sv.examTab, 'Lịch thi')
    assert.equal(gv.examTab, 'Lịch thi')
    assert.equal(gv.unit, 'buổi dạy')
    assert.equal(sv.unit, 'tiết học')
    assert.match(gv.addClass, /buổi dạy/)
    assert.equal(sv.addClass, '')                         // sinh viên không có nút thêm
  })
  test('Đào tạo và Admin xếp lịch cho các lớp; vai trò lạ rơi về nhãn sinh viên', () => {
    assert.equal(scheduleText('training').nav, 'Xếp lịch học & thi')
    assert.equal(scheduleText('admin').title, 'Xếp lịch học & Lịch thi')
    assert.equal(scheduleText().nav, scheduleText('student').nav)
  })
  test('giáo viên không còn chữ "Lịch học" ở trang lịch; sinh viên không có chữ "giảng dạy"', () => {
    const gv = Object.values(scheduleText('teacher')).join(' | '), sv = Object.values(scheduleText('student')).join(' | ')
    assert.equal(/Lịch học|lớp học trực tuyến/i.test(gv), false)
    assert.equal(/giảng dạy|buổi dạy|dạy/i.test(sv), false)
  })
  test('navLabel chỉ đổi mục lịch; mục khác giữ nhãn gốc', () => {
    assert.equal(navLabel({ key: 'schedule', label: 'x' }, 'teacher'), 'Lịch giảng dạy & Lịch thi')
    assert.equal(navLabel({ key: 'calendar', label: 'x' }, 'student'), 'Lịch học theo tháng')
    assert.equal(navLabel({ key: 'quiz', label: 'Trắc nghiệm' }, 'teacher'), 'Trắc nghiệm')
  })
})

describe('Thi trực tuyến trên trang', () => {
  const exam = (o = {}) => ({ id: 1, subjectId: 5, date: '2026-11-20', start: '18:00', end: '19:30', ...o })
  const at = (hhmm) => Date.parse(`2026-11-20T${hhmm}:00+07:00`)
  test('lịch thi có quizId là thi trên trang; chỉ hình thức trực tuyến/trắc nghiệm được gắn đề', () => {
    assert.equal(hasRoomQuiz(exam({ quizId: 3 })), true)
    assert.equal(hasRoomQuiz(exam()), false)
    assert.equal(hasRoomQuiz(exam({ quizId: '' })), false)
    assert.equal(canUseRoomQuiz('online'), true)
    assert.equal(canUseRoomQuiz('tracNghiem'), true)
    assert.equal(canUseRoomQuiz('tuLuan'), false)
  })
  test('khung giờ thi theo giờ Việt Nam; thiếu hoặc sai giờ kết thúc thì 90 phút', () => {
    assert.deepEqual(examWindow(exam()), { start: at('18:00'), end: at('19:30') })
    assert.equal(examWindow(exam({ end: '' })).end, at('19:30'))
    assert.equal(examWindow(exam({ end: '17:00' })).end, at('19:30'))
    assert.equal(examWindow(exam({ date: '' })), null)
    assert.equal(examWindow(exam({ start: '25:00' })), null)
  })
  test('giai đoạn: chưa đến giờ, đang thi, đã kết thúc, không rõ', () => {
    assert.equal(examPhase(exam(), at('17:59')), 'upcoming')
    assert.equal(examPhase(exam(), at('18:00')), 'open')
    assert.equal(examPhase(exam(), at('19:30')), 'open')
    assert.equal(examPhase(exam(), at('19:31')), 'ended')
    assert.equal(examPhase({ id: 2 }), 'unknown')
  })
  test('đề có thể gắn: cùng môn, chưa đóng, không phải đề bị khóa', () => {
    const qs = [{ id: 1, subjectId: 5, status: 'draft' }, { id: 2, subjectId: 5, status: 'active' }, { id: 3, subjectId: 5, status: 'closed' }, { id: 4, subjectId: 6, status: 'active' }]
    assert.deepEqual(quizzesForExam(qs, 5).map(q => q.id), [1, 2])
  })
  test('đồng hồ đếm ngược và mã truy cập', () => {
    assert.equal(formatCountdown(65000), '01:05')
    assert.equal(formatCountdown(3725000), '1:02:05')
    assert.equal(formatCountdown(-5), '00:00')
    assert.equal(validAccessCode('Thi2611'), true)
    assert.equal(validAccessCode('abc'), false)
    assert.equal(validAccessCode('a b c d'), false)
    assert.equal(validAccessCode('x'.repeat(13)), false)
  })
  test('thông báo lỗi tiếng Việt cho từng mã lỗi của máy chủ', () => {
    for (const c of ['exam-bad-code', 'exam-no-code', 'exam-not-started', 'exam-ended', 'exam-locked', 'already-submitted'])
      assert.notEqual(examErrorText(c), 'Không vào được phòng thi.')
    assert.equal(examErrorText('lạ', 'x'), 'x')
  })
})

// Lỗi L1 (kiểm thử PR56 trên web thật 19/11/2026): máy chủ trả 409 nhưng giao diện không báo, và mọi lần lưu môn
// sau đó trong cùng tab đều bị từ chối theo.
describe('Lưu dữ liệu chung bị máy chủ từ chối (L1)', () => {
  const err = (code, message = 'x') => Object.assign(new Error(message), { code })

  test('serverRejected: 4xx và mã lỗi của máy chủ là bị từ chối; lỗi mạng, 5xx thì không', () => {
    assert.equal(serverRejected(err('subject-in-use')), true)
    assert.equal(serverRejected(err('permission-denied')), true)
    assert.equal(serverRejected(err('http-409')), true)
    assert.equal(serverRejected(err('http-502')), false)
    assert.equal(serverRejected(new TypeError('Failed to fetch')), false)
    assert.equal(serverRejected(null), false)
  })

  test('keysToReload: bị chặn vì môn còn dữ liệu thì tải lại cả các khóa máy chủ đếm', () => {
    assert.deepEqual(keysToReload('subjects', err('subject-in-use')), ['subjects', ...USAGE_KEYS])
    assert.deepEqual(keysToReload('materials', err('permission-denied')), ['materials'])
    assert.equal(new Set(keysToReload('materials', err('subject-in-use'))).size, 1 + USAGE_KEYS.length - 1)
  })

  test('saveErrorText: nêu khóa, câu của máy chủ, và nói rõ đã khôi phục hay cần tải lại', () => {
    const t = saveErrorText('subjects', err('subject-in-use', 'Chưa bớt được môn D: còn 1 tài liệu. Hãy xử lý các mục đó trước.'))
    assert.match(t, /môn học/)
    assert.match(t, /còn 1 tài liệu\. Hãy xử lý các mục đó trước\. Màn hình đã được đưa về/)
    assert.doesNotMatch(t, /\.\./)
    assert.match(saveErrorText('news', new TypeError('Failed to fetch')), /tin tức.*kiểm tra kết nối/)
  })

  test('echoGuard: bỏ qua bản vừa đọc và bản vừa gửi dù useEffect chạy lại nhiều lần; bản khác thì gửi', () => {
    const g = echoGuard(); const v = [1], moi = [1]
    g.mark('subjects', v)
    assert.equal(g.skip('subjects', v), true)
    assert.equal(g.skip('subjects', v), true)      // quyền hoặc người dùng đổi làm useEffect chạy lại
    assert.equal(g.skip('news', v), false)         // khóa khác, chưa đọc lần nào
    assert.equal(g.skip('subjects', moi), false)   // khác tham chiếu: người dùng vừa sửa
    assert.equal(g.skip('subjects', moi), true)    // đã gửi rồi
    assert.equal(g.skip('subjects', v), false)     // quay lại bản cũ cũng là một thay đổi, phải gửi
  })

  // Mô phỏng đúng tình huống trên web thật: trang chưa biết tài liệu của môn D (người khác vừa thêm), xóa D, rồi sửa môn A.
  test('L1: sau 409, màn hình về đúng máy chủ và lần sửa tiếp theo được lưu', async () => {
    const server = {
      data: { subjects: [{ id: 'A', credits: 1 }, { id: 'D' }], materials: [{ id: 'm2', subjectId: 'D' }], schedule: [] },
      puts: 0,
      async put(key, value) {   // như check_subject_removal: bỏ môn còn dữ liệu thì 409, không ghi
        this.puts++
        const next = { ...this.data, [key]: value }
        const gone = this.data.subjects.filter(s => !next.subjects.some(x => x.id === s.id))
        if (gone.some(s => next.materials.some(m => m.subjectId === s.id))) throw err('subject-in-use', 'Chưa bớt được môn D: còn 1 tài liệu.')
        this.data = structuredClone(next)
      },
    }
    const state = { subjects: structuredClone(server.data.subjects), materials: [], schedule: [] }   // trang đã cũ
    const echo = echoGuard(); const shown = []; const waits = []
    const persist = (key, value) => {   // giống useEffect + persistShared trong app.js
      if (echo.skip(key, value)) return
      waits.push(server.put(key, value).catch(async e => shown.push(await recoverFromSaveError(key, e, {
        loadShared: async () => structuredClone(server.data), setters, echo,
      }))))
    }
    const setters = Object.fromEntries(Object.keys(state).map(k => [k, v => { state[k] = v; persist(k, v) }]))
    const settle = async () => { while (waits.length) await waits.shift() }

    setters.subjects(state.subjects.filter(s => s.id !== 'D'))   // xóa D trên trang cũ
    await settle()
    assert.equal(shown.length, 1)
    assert.match(shown[0], /còn 1 tài liệu/)
    assert.deepEqual(state.subjects.map(s => s.id), ['A', 'D'])   // D hiện lại
    assert.deepEqual(state.materials.map(m => m.id), ['m2'])       // và hiện dữ liệu đang chặn
    assert.equal(server.puts, 1)                                   // không gửi ngược bản vừa tải

    setters.subjects(state.subjects.map(s => s.id === 'A' ? { ...s, credits: 2 } : s))   // sửa A
    await settle()
    assert.equal(shown.length, 1)
    assert.equal(server.data.subjects.find(s => s.id === 'A').credits, 2)   // trước khi sửa: máy chủ vẫn 1
    assert.ok(server.data.subjects.some(s => s.id === 'D'))
  })

  test('lỗi mạng: không đổi màn hình, chỉ báo', async () => {
    let loaded = false; const set = []
    const t = await recoverFromSaveError('subjects', new TypeError('Failed to fetch'), {
      loadShared: async () => { loaded = true; return {} }, setters: { subjects: v => set.push(v) }, echo: echoGuard(),
    })
    assert.equal(loaded, false); assert.equal(set.length, 0); assert.match(t, /kiểm tra kết nối/)
  })
})

describe('Người dùng của phiên (utils/sessionUser.js, biên bản 45)', () => {
  const tk = { uid: 'u1', username: 'gv01' }
  test('giữ đủ trường phân quyền trong hồ sơ, gồm postScopes', () => {
    const hs = { name: 'Cô A', role: 'teacher', subjectIds: [], sections: [{ classId: 'K1', subjectId: 3 }], postScopes: ['training'],
      classId: 'K1', className: 'Lớp K1', avatar: '/a.jpg' }
    assert.deepEqual(sessionUser(tk, hs), { ...tk, ...hs })
  })
  test('chưa có hồ sơ: sinh viên, tên là tên đăng nhập, không giới hạn môn', () => {
    const u = sessionUser(tk, null)
    assert.equal(u.name, 'gv01'); assert.equal(u.role, 'student'); assert.equal(u.subjectIds, null); assert.equal(u.avatar, '')
  })
  test('app.js và Login.js cùng dùng hàm này, không tự dựng đối tượng', () => {
    for (const f of ['app.js', 'components/Login.js']) {
      const src = readFileSync(new URL('../' + f, import.meta.url), 'utf8')
      assert.match(src, /sessionUser\(/); assert.doesNotMatch(src, /subjectIds:\s*(profile|userDoc)/)
    }
  })
})

describe('D3 mục 2 – trang Tiện ích (V7)', () => {
  const src = readFileSync(new URL('../pages/Tools.js', import.meta.url), 'utf8')
  test('không còn chạy chuỗi bằng Function() hay eval', () => {
    assert.doesNotMatch(src, /\bFunction\s*\(|\beval\s*\(/)
  })
  test('đã bỏ Máy tính bỏ túi, Dịch thuật, Giải trí', () => {
    for (const name of ['Calculator', 'Translator', 'Entertainment'])
      assert.doesNotMatch(src, new RegExp(`\\b${name}\\b`))
  })
})

describe('Kho sách điện tử (Thư viện)', () => {
  const books = [
    { id: 'dac-nhan-tam', title: 'Đắc nhân tâm', author: 'Dale Carnegie', genre: 'ky-nang', size: 2621440, pages: 120 },
    { id: 'thanh-kiem-2', title: 'Thanh kiếm và lá chắn – Tập 2', author: 'Vađim Kôgiepnhicốp', genre: 'van-hoc-nn', series: 'Thanh kiếm và lá chắn', size: 9000000, pages: 400 },
    { id: 'thanh-kiem-10', title: 'Thanh kiếm và lá chắn – Tập 10', author: 'Vađim Kôgiepnhicốp', genre: 'van-hoc-nn', series: 'Thanh kiếm và lá chắn', size: 9500000, pages: 420 },
    { id: 'hlm', title: 'Hồng Lâu Mộng', author: 'Tào Tuyết Cần', genre: 'van-hoc-nn', size: 18000000, pages: 312 },
    { id: 'la', title: 'Sách lạ', genre: 'the-loai-khong-co', size: 100 },
  ]
  test('tìm không phân biệt dấu và hoa thường, mọi từ khóa đều phải có', () => {
    assert.equal(foldText('Đắc Nhân Tâm'), 'dac nhan tam')
    assert.deepEqual(filterBooks(books, { q: 'dac nhan' }).map(b => b.id), ['dac-nhan-tam'])
    assert.deepEqual(filterBooks(books, { q: 'tuyet can' }).map(b => b.id), ['hlm'])
    assert.deepEqual(filterBooks(books, { q: 'thanh kiem tap' }).map(b => b.id), ['thanh-kiem-2', 'thanh-kiem-10'])
    assert.deepEqual(filterBooks(books, { q: 'dac xyz' }), [])
    assert.equal(filterBooks(books, { q: '  ' }).length, books.length)
  })
  test('lọc theo thể loại; thể loại lạ nằm trong "Khác"', () => {
    assert.deepEqual(filterBooks(books, { genre: 'van-hoc-nn' }).map(b => b.id), ['thanh-kiem-2', 'thanh-kiem-10', 'hlm'])
    assert.deepEqual(filterBooks(books, { genre: 'khac' }).map(b => b.id), ['la'])
    assert.deepEqual(genreCounts(books), { 'ky-nang': 1, 'van-hoc-nn': 3, khac: 1 })
    assert.equal(genreOf({ genre: 'khong-co' }), GENRES.khac)
  })
  test('sắp xếp theo tên (số tự nhiên: Tập 2 trước Tập 10), dung lượng, số trang', () => {
    assert.deepEqual(sortBooks(books, 'title').map(b => b.id).slice(0, 4), ['dac-nhan-tam', 'hlm', 'la', 'thanh-kiem-2'])
    assert.ok(sortBooks(books, 'title').map(b => b.id).indexOf('thanh-kiem-2') < sortBooks(books, 'title').map(b => b.id).indexOf('thanh-kiem-10'))
    assert.equal(sortBooks(books, 'size')[0].id, 'la')
    assert.equal(sortBooks(books, 'pages')[0].id, 'la')
    assert.equal(books[0].id, 'dac-nhan-tam')            // không đổi mảng gốc
  })
  test('dung lượng, đường dẫn tệp, dòng nguồn', () => {
    assert.equal(formatSize(2621440), '3 MB')
    assert.equal(formatSize(1610612736), '1.5 GB')
    assert.equal(formatSize(2048), '2 KB')
    assert.equal(formatSize(0), '0 B')
    assert.equal(bookFileUrl('hong-lau-mong'), '/api/files/library/hong-lau-mong.pdf')
    assert.equal(sourceLine({ sourceName: 'Internet Archive', sourceId: 'HongLauMong_201512' }), 'Internet Archive · HongLauMong_201512')
    assert.equal(sourceLine({ sourceName: 'Internet Archive (tải thủ công, không có mã mục)' }), 'Internet Archive (tải thủ công, không có mã mục)')
  })
  test('chỉ mở liên kết nguồn https tới archive.org', () => {
    assert.equal(safeSourceUrl('https://archive.org/details/HongLauMong_201512'), 'https://archive.org/details/HongLauMong_201512')
    assert.equal(safeSourceUrl('javascript:alert(1)'), '')
    assert.equal(safeSourceUrl('https://evil.example/details/x'), '')
    assert.equal(safeSourceUrl(''), '')
  })
})

describe('[D3] mục 14 – Nhập danh sách lớp từ CSV/Excel', () => {
  test('CSV dấu phẩy, tiêu đề có dấu, có BOM; mã lớp đổi in hoa, ô có dấu phẩy trong ngoặc kép', () => {
    const { rows, errors } = parseClassList('\uFEFFMSSV,Họ tên,Lớp,Khóa\n2401001,Nguyễn Văn A,cntt24-01,2024-2028\n2401002,"Lê, B",CNTT24-01,')
    assert.deepEqual(errors, [])
    assert.deepEqual(rows.map(r => [r.mssv, r.name, r.classId, r.cohort]),
      [['2401001', 'Nguyễn Văn A', 'CNTT24-01', '2024-2028'], ['2401002', 'Lê, B', 'CNTT24-01', '']])
  })
  test('dán từ Excel (tab), tiêu đề không dấu, không có cột khóa', () => {
    const { rows, errors } = parseClassList('mssv\tho_ten\tlop\n2401003\tTrần C\tCNTT24-02')
    assert.deepEqual(errors, [])
    assert.equal(rows[0].classId, 'CNTT24-02')
  })
  test('thiếu cột bắt buộc → báo lỗi dòng 1, không nhận dòng nào', () => {
    const { rows, errors } = parseClassList('mssv,ho_ten\n2401001,A')
    assert.equal(rows.length, 0)
    assert.equal(errors[0].line, 1)
  })
  test('báo lỗi đúng số dòng, các dòng đúng vẫn nhận', () => {
    const { rows, errors } = parseClassList('mssv,ho_ten,lop\n24A01,A,CNTT24-01\n2401004,,CNTT24-01\n2401005,E,CNTT 24\n2401006,F,CNTT24-01')
    assert.deepEqual(errors.map(e => e.line), [2, 3, 4])
    assert.deepEqual(rows.map(r => r.mssv), ['2401006'])
  })
  test('mã SV lặp trong tệp → dòng sau báo lỗi', () => {
    const { rows, errors } = parseClassList('mssv,ho_ten,lop\n2401001,A,CNTT24-01\n2401001,B,CNTT24-01')
    assert.equal(rows.length, 1)
    assert.equal(errors[0].line, 3)
  })
  test(`quá ${MAX_ROWS} dòng → báo lỗi`, () => {
    const body = Array.from({ length: MAX_ROWS + 1 }, (_, i) => `${2400000 + i},SV ${i},CNTT24-01`).join('\n')
    const { errors } = parseClassList('mssv,ho_ten,lop\n' + body)
    assert.ok(errors.some(e => e.line === 0))
  })
  test('tệp trống; validateRow; tên đăng nhập = sv + mã SV', () => {
    assert.equal(parseClassList('').errors[0].message, 'Tệp trống.')
    assert.equal(validateRow({ mssv: '2401001', name: 'A', classId: 'CNTT24-01' }), null)
    assert.equal(usernameOf('2401001'), 'sv2401001')
  })
  test('khóa phải có dạng 2024-2028 như dữ liệu hiện có; để trống thì vẫn nhận', () => {
    const { rows, errors } = parseClassList('mssv,ho_ten,lop,khoa\n2401007,G,CNTT24-01,K24\n2401008,H,CNTT24-01,2024-2028\n2401009,I,CNTT24-01,')
    assert.deepEqual(errors.map(e => e.line), [2])
    assert.deepEqual(rows.map(r => r.cohort), ['2024-2028', ''])
  })
})

test('Hạn đề trắc nghiệm tính hết ngày theo giờ Việt Nam (ca 24)', () => {
  assert.equal(quizDuePassed('2026-11-18', new Date('2026-11-18T00:30:00Z')), false) // 7:30 sáng ngày hạn
  assert.equal(quizDuePassed('2026-11-18', new Date('2026-11-18T16:59:59Z')), false) // 23:59:59 giờ VN
  assert.equal(quizDuePassed('2026-11-18', new Date('2026-11-18T17:00:00Z')), true)  // 0:00 ngày 19/11 giờ VN
  assert.equal(quizDuePassed('', new Date()), false)
  assert.equal(quizDuePassed('abc', new Date()), false)
})

test('Đếm lượt nộp của từng đề từ quizResults (ca 19)', () => {
  const m = countSubmissionsByQuiz([{ quizId: 1 }, { quizId: 1 }, { quizId: '2' }])
  assert.equal(m.get('1'), 2)
  assert.equal(m.get('2'), 1)
  assert.equal(m.get('3'), undefined)
  assert.equal(countSubmissionsByQuiz().size, 0)
})

describe('[D3] mục 16 – Lịch theo tháng (pages/MonthCalendar.js)', () => {
  test('lưới bắt đầu từ Thứ Hai, đủ số tuần chứa tháng, không thừa hàng toàn ngày tháng sau', () => {
    const nov = monthGrid(2026, 10)                       // 01/11/2026 là Chủ nhật → 6 tuần
    assert.equal(nov.length, 42)
    assert.equal(nov[0].date, '2026-10-26'); assert.equal(nov[6].date, '2026-11-01'); assert.equal(nov.at(-1).date, '2026-12-06')
    assert.equal(nov.filter(c => c.inMonth).length, 30)
    const dec = monthGrid(2026, 11)                       // qua năm: ô cuối là 03/01/2027
    assert.equal(dec.length, 35); assert.equal(dec[0].date, '2026-11-30'); assert.equal(dec.at(-1).date, '2027-01-03')
    const feb = monthGrid(2027, 1)                        // 01/02/2027 là Thứ Hai, 28 ngày → đúng 4 hàng
    assert.equal(feb.length, 28); assert.equal(feb.every(c => c.inMonth), true)
    for (const g of [nov, dec, feb]) {
      assert.equal(g.length % 7, 0)
      for (let i = 0; i < g.length; i += 7) assert.equal(tkbDay(g[i].date), 2)          // mỗi hàng mở đầu bằng Thứ Hai
    }
  })
  test('buổi học lặp theo thứ trong khoảng ngày học kỳ, lịch thi đúng ngày, trong ngày xếp theo giờ', () => {
    const schedule = [
      { id: 1, subjectId: 1, day: 3, start: '13:30', startDate: '2026-09-07', endDate: '2026-11-20' },   // Thứ Ba, hết học kỳ 20/11
      { id: 2, subjectId: 2, day: 8, start: '18:00' },                                                  // Chủ nhật, không giới hạn ngày
    ]
    const exams = [
      { id: 9, subjectId: 1, date: '2026-11-17', start: '07:30' },
      { id: 10, subjectId: 2, date: '2026-12-01', start: '07:30' },                                     // tháng sau, không hiện
    ]
    const ev = monthEvents(2026, 10, schedule, exams)
    assert.deepEqual(Object.keys(ev).filter(d => ev[d].some(e => e.kind === 'class' && e.id === 1)), ['2026-11-03', '2026-11-10', '2026-11-17'])
    assert.deepEqual(Object.keys(ev).filter(d => ev[d].some(e => e.id === 2)), ['2026-11-01', '2026-11-08', '2026-11-15', '2026-11-22', '2026-11-29'])
    assert.deepEqual(ev['2026-11-17'].map(e => `${e.kind}:${e.start}`), ['exam:07:30', 'class:13:30'])   // thi buổi sáng đứng trước
    assert.equal(ev['2026-11-24'], undefined)                                   // Thứ Ba sau khi hết học kỳ, ngày trống không có khóa
    assert.equal(Object.values(ev).flat().some(e => e.id === 10), false)
    const keys = Object.values(ev).flat().map(e => e.key)
    assert.equal(new Set(keys).size, keys.length)                              // khóa React không trùng giữa các tuần
  })
  test('cùng một buổi học như thời khóa biểu theo tuần (classOnDate) ở mọi ngày trong tháng', () => {
    const schedule = [2, 3, 4, 5, 6, 7, 8].map((day, i) => ({ id: i + 1, day, start: '07:30', startDate: '2026-11-10', endDate: '2026-11-25' }))
    const ev = monthEvents(2026, 10, schedule, [])
    for (let d = 1; d <= 30; d++) {
      const iso = `2026-11-${String(d).padStart(2, '0')}`
      assert.deepEqual((ev[iso] || []).map(e => e.id), schedule.filter(c => classOnDate(c, iso)).map(c => c.id), iso)
    }
  })
  test('dữ liệu thiếu giờ hoặc danh sách rỗng không làm lỗi trang', () => {
    assert.deepEqual(monthEvents(2026, 10), {})
    const ev = monthEvents(2026, 10, [{ id: 1, day: 2 }], [{ id: 2, date: '2026-11-02', start: '08:00' }])
    assert.deepEqual(ev['2026-11-02'].map(e => e.kind), ['class', 'exam'])
  })
})

describe('Khoảng hiển thị dữ liệu – N năm học gần nhất, dữ liệu cũ xem/trích lục bằng bộ lọc', () => {
  const cur = { start: 2026, ky: 1, namHoc: '2026-2027' }
  const subs = [
    { id: 1, namHoc: '2023-2024', ky: 1 }, { id: 2, namHoc: '2024-2025', ky: 2 },
    { id: 3, namHoc: '2026-2027', ky: 1 }, { id: 4 },
  ]
  const subjectOf = (id) => subs.find(s => s.id === id)
  test('số năm hiển thị: mặc định 3, giới hạn 2–5', () => {
    assert.equal(clampDisplayYears(undefined), 3)
    assert.equal(clampDisplayYears('abc'), 3)
    assert.equal(clampDisplayYears(1), 2)
    assert.equal(clampDisplayYears(9), 5)
    assert.equal(clampDisplayYears(4), 4)
  })
  test('năm học hiện tại 2026-2027, 3 năm → hiển thị từ 2024-2025', () => {
    assert.equal(recentFrom(3, cur), 2024)
    assert.equal(namHocFrom(recentFrom(3, cur)), '2024-2025')
    assert.equal(recentFrom(2, cur), 2025)
  })
  test('năm của mục: theo học kỳ của mục/học phần; không có thì theo ngày (tháng 8 sang năm học mới)', () => {
    assert.equal(itemStartYear({ subjectId: 1 }, subjectOf), 2023)
    assert.equal(itemStartYear({ namHoc: '2025-2026', ky: 2, subjectId: 1 }, subjectOf), 2025)
    assert.equal(itemStartYear({ dueDate: '2024-07-31' }), 2023)
    assert.equal(itemStartYear({ dueDate: '2024-08-01' }), 2024)
    assert.equal(itemStartYear({ subjectId: 4 }, subjectOf), null)
  })
  test('mục cũ: ngoài khoảng hiển thị; mục không rõ năm không bị coi là cũ', () => {
    assert.equal(isOldItem({ subjectId: 1 }, 3, subjectOf, cur), true)
    assert.equal(isOldItem({ subjectId: 2 }, 3, subjectOf, cur), false)
    assert.equal(isOldItem({ subjectId: 2 }, 2, subjectOf, cur), true)
    assert.equal(isOldItem({ subjectId: 4 }, 3, subjectOf, cur), false)
  })
  test('inTerm với TERM_RECENT / TERM_OLD tách đúng hai phần, cộng lại đủ cả danh sách', () => {
    const items = [{ subjectId: 1 }, { subjectId: 2 }, { subjectId: 3 }, { subjectId: 4 }, { dueDate: '2020-01-01' }]
    const recent = items.filter(x => inTerm(x, TERM_RECENT, subjectOf, 3))
    const old = items.filter(x => inTerm(x, TERM_OLD, subjectOf, 3))
    // dùng năm học hiện tại thật nên chỉ kiểm tra phần không phụ thuộc ngày chạy
    assert.equal(recent.length + old.length, items.length)
    assert.ok(old.some(x => x.dueDate === '2020-01-01'))
    assert.ok(recent.some(x => x.subjectId === 4))
    assert.equal(items.filter(x => inTerm(x, '', subjectOf, 3)).length, items.length)
  })
  test('chia danh sách học kỳ thành gần đây và dữ liệu cũ', () => {
    const opts = termChoices(subs, cur)
    const { recent, old, from } = splitTermChoices(opts, 3, cur)
    assert.equal(from, 2024)
    assert.deepEqual(recent.map(t => t.key), ['2026-2027|1', '2024-2025|2'])
    assert.deepEqual(old.map(t => t.key), ['2023-2024|1'])
  })
  test('defaultTermSel giữ nguyên: không có học kỳ hiện tại → chuỗi rỗng (trang có khoảng hiển thị dùng || TERM_RECENT)', () => {
    assert.equal(defaultTermSel([{ namHoc: '2020-2021', ky: 1 }], cur), '')
  })
})

describe('Tiện ích – Điểm cuối kỳ cần đạt và Pomodoro', () => {
  const L1 = { cc: 10, bt: 15, gk: 20, ck: 55 }
  test('ví dụ L1 của quy chế: CC 9, BT 7, GK 6,5 → cuối kỳ 7,0 thì điểm môn 7,1', () => {
    assert.deepEqual(neededFinal(L1, { cc: 9, bt: 7, gk: 6.5 }, 7.1), { need: 7, status: 'ok' })
    assert.deepEqual(neededFinal(L1, { cc: 9, bt: 7, gk: 6.5 }, 4), { need: 1.3, status: 'ok' })
  })
  test('đã chắc chắn đạt, không thể đạt, dữ liệu sai', () => {
    assert.equal(neededFinal(L1, { cc: 10, bt: 10, gk: 10 }, 4).status, 'done')
    assert.equal(neededFinal(L1, { cc: 0, bt: 0, gk: 0 }, 8.5).status, 'impossible')
    assert.equal(neededFinal(L1, { cc: 9, bt: '', gk: 6 }, 4).status, 'invalid')
    assert.equal(neededFinal(L1, { cc: 11, bt: 7, gk: 6 }, 4).status, 'invalid')
    assert.equal(neededFinal({ cc: 10, bt: 10, gk: 10, ck: 60 }, { cc: 9, bt: 7, gk: 6 }, 4).status, 'invalid')
  })
  test('quy đổi điểm chữ', () => {
    assert.equal(toLetter(8.5).letter, 'A')
    assert.equal(toLetter(3.9).pass, false)
    assert.equal(toLetter(''), null)
  })
  test('Pomodoro: giây còn lại, deadline chưa xong, thống kê phiên', () => {
    assert.equal(secondsLeft(10500, 0), 11)
    assert.equal(secondsLeft(0, 5000), 0)
    const dl = [{ id: 1, dueDate: '2026-12-05', status: 'pending' }, { id: 2, dueDate: '2026-12-01', status: 'completed' }, { id: 3, dueDate: '2026-11-30', status: 'in_progress' }]
    assert.deepEqual(openDeadlines(dl).map(d => d.id), [3, 1])
    const log = [{ date: '2026-11-25', mins: 25, deadlineId: '1' }, { date: '2026-11-25', mins: 50, deadlineId: null }, { date: '2026-11-24', mins: 25, deadlineId: '1' }]
    assert.deepEqual(pomoStats(log, '2026-11-25', '1'), { todayCount: 2, todayMins: 75, taskCount: 2 })
  })
})
describe('Tiện ích – Lập kế hoạch ôn thi', () => {
  const T = ['C1', 'C2', 'C3', 'C4', 'C5']
  test('đủ ngày: mỗi ngày một mục, ngày trước hôm thi để ôn tổng hợp, không xếp vào ngày thi', () => {
    const p = buildStudyPlan('2026-11-26', '2026-12-03', T)
    assert.deepEqual(p.map(x => x.date), ['2026-11-26', '2026-11-27', '2026-11-28', '2026-11-29', '2026-11-30', '2026-12-01', '2026-12-02'])
    assert.deepEqual(p.slice(0, 5).map(x => x.topics.join()), T)
    assert.equal(p[5].kind, 'review'); assert.equal(p.at(-1).kind, 'review')
  })
  test('ít ngày: gộp nhiều mục một ngày, không bỏ sót mục nào; thi ngày mai dồn hết vào hôm nay; thi hôm nay thì không lập', () => {
    const p = buildStudyPlan('2026-11-26', '2026-11-29', T)
    assert.deepEqual(p.map(x => x.topics.join()), ['C1,C2,C3', 'C4,C5', 'Ôn tổng hợp, xem lại phần còn yếu'])
    assert.deepEqual(buildStudyPlan('2026-11-26', '2026-11-27', T)[0].topics, T)
    assert.deepEqual(buildStudyPlan('2026-11-26', '2026-11-26', T), [])
  })
  test('lập lại từ hôm nay giữ phần đã xong, chia lại phần còn thiếu; tiến độ đếm ngày chậm', () => {
    const p = buildStudyPlan('2026-11-26', '2026-12-03', T)
    const done = { '2026-11-26': true }
    assert.deepEqual(planProgress(p, done, '2026-11-28'), { done: 1, total: 7, behind: 1 })
    assert.deepEqual(replan(p, done, '2026-11-28', '2026-12-03').flatMap(x => x.kind === 'study' ? x.topics : []), ['C2', 'C3', 'C4', 'C5'])
  })
  test('tách nội dung, chọn kỳ thi sắp tới, nhãn ngày', () => {
    assert.deepEqual(parseTopics('a\n\n b \na\nc'), ['a', 'b', 'c'])
    const ex = upcomingExams([{ id: 1, subjectId: 1, date: '2026-11-20' }, { id: 2, subjectId: 2, date: '2026-12-05' }, { id: 3, subjectId: 1, date: '2026-12-01' }], [{ id: 1, name: 'Toán' }], '2026-11-26')
    assert.deepEqual(ex.map(e => [e.id, e.subjectName]), [[3, 'Toán'], [2, 'Môn học']])
    assert.equal(dayLabel('2026-11-29'), 'CN 29/11')
  })
})

describe('Tiện ích – Chuyển đổi tệp (ảnh → PDF)', () => {
  const pdfText = (u) => new TextDecoder('latin1').decode(u)
  test('PDF có đủ trang, bảng xref trỏ đúng từng đối tượng, ảnh ngang ra trang ngang', () => {
    const t = pdfText(buildPdf([{ bytes: new Uint8Array(100), width: 800, height: 1200 }, { bytes: new Uint8Array(50), width: 1600, height: 900 }]))
    assert.ok(t.startsWith('%PDF-1.4')); assert.ok(t.endsWith('%%EOF\n')); assert.match(t, /\/Count 2/)
    const x = +t.match(/startxref\n(\d+)/)[1]
    assert.equal(t.slice(x, x + 4), 'xref')
    const offs = [...t.slice(x).matchAll(/(\d{10}) 00000 n/g)].map(m => +m[1])
    offs.forEach((o, i) => assert.ok(t.startsWith(`${i + 1} 0 obj`, o)))
    assert.deepEqual(t.match(/MediaBox \[[^\]]+\]/g), ['MediaBox [0 0 595.28 841.89]', 'MediaBox [0 0 841.89 595.28]'])
    assert.throws(() => buildPdf([]))
  })
  test('thu nhỏ, đặt vừa trang, tên tệp, dung lượng, đổi thứ tự', () => {
    assert.deepEqual(scaleDown(4000, 3000, 1800), { w: 1800, h: 1350 })
    assert.deepEqual(scaleDown(800, 600, 1800), { w: 800, h: 600 })
    const b = fitToPage(1000, 1000); assert.ok(b.w <= 595.28 - 48 + 1e-9 && Math.abs(b.w - b.h) < 1e-9)
    assert.equal(outputName('bai lam:1.png', 'pdf'), 'bai lam_1.pdf')
    assert.equal(fileSize(1536), '1,5 KB')
    assert.deepEqual(moveItem([1, 2, 3], 0, 1), [2, 1, 3]); assert.deepEqual(moveItem([1, 2, 3], 0, -1), [1, 2, 3])
  })
})

describe('Tiện ích – Ôn thi: điểm hiện tại so với mục tiêu', () => {
  const L1 = { weights: { cc: 10, bt: 15, gk: 20, ck: 55 } }
  const have = { cc: 9, bt: 7, gk: 6.5, ck: null }
  test('mục tiêu lấy đúng thang điểm chữ, từ qua môn lên cao dần; gợi ý mức kế tiếp', () => {
    assert.deepEqual(GOAL_TARGETS.map(t => t.score), LETTER_SCALE.slice(0, -1).map(l => l[0]).reverse())
    assert.equal(GOAL_TARGETS[0].label, 'Qua môn (D)')
    assert.deepEqual([null, 3.9, 4, 6.8, 7, 9.2].map(suggestTarget), [4, 4, 5, 7, 8, 8.5])
  })
  test('thiếu một cột: điểm cần đạt khớp neededFinal ở mọi mức', () => {
    for (const { score } of GOAL_TARGETS) {
      const a = goalAnalysis(L1, have, score), b = neededFinal(L1.weights, have, score)
      assert.equal(a.status, b.status, String(score))
      if (a.status === 'ok') assert.equal(a.need, b.need, String(score))
    }
    const a = goalAnalysis(L1, have, 7)
    assert.deepEqual([a.status, a.need, a.missing, a.official], ['ok', 6.8, ['ck'], false])
    assert.equal(subjectScore(L1, { ...have, ck: 6.8 }).final, 7)
    assert.ok(subjectScore(L1, { ...have, ck: 6.7 }).final < 7)
  })
  test('thiếu nhiều cột: cùng một mức tối thiểu cho mọi cột còn thiếu', () => {
    const a = goalAnalysis(L1, { cc: 9, bt: 7 }, 5.5)
    assert.deepEqual([a.status, a.missing], ['ok', ['gk', 'ck']])
    assert.ok(subjectScore(L1, { cc: 9, bt: 7, gk: a.need, ck: a.need }).final >= 5.5)
    assert.ok(subjectScore(L1, { cc: 9, bt: 7, gk: a.need - 0.1, ck: a.need - 0.1 }).final < 5.5)
    assert.deepEqual(goalAnalysis(L1, {}, 4).need, 4)          // chưa có cột nào: làm tròn 3,95 → 4,0
    assert.equal(goalAnalysis(L1, {}, 4).current, null)
  })
  test('không thể đạt, đã chắc chắn đạt, đã đủ điểm', () => {
    const no = goalAnalysis(L1, { cc: 2, bt: 1, gk: 1 }, 8.5)
    assert.deepEqual([no.status, no.high, no.need], ['impossible', 6.1, null])
    const yes = goalAnalysis(L1, { cc: 10, bt: 10, gk: 10 }, 4)
    assert.deepEqual([yes.status, yes.need, yes.low], ['done', 0, 4.5])
    const full = { cc: 9, bt: 7, gk: 6.5, ck: 7 }
    assert.deepEqual([goalAnalysis(L1, full, 7).status, goalAnalysis(L1, full, 8).status, goalAnalysis(L1, full, 7).current], ['achieved', 'failed', 7.1])
  })
  test('môn thực hành bỏ cột trọng số 0; môn có cả lý thuyết và thực hành tính theo tín chỉ', () => {
    assert.deepEqual(goalParts({ weights: PRESETS.H1 }), ['cc', 'bt', 'ck'])
    const pol = { ...L1, practice: { enabled: true, theoryCredits: 2, practiceCredits: 1 } }
    assert.deepEqual(goalParts(pol), ['cc', 'bt', 'gk', 'ck', 'th'])
    const a = goalAnalysis(pol, { cc: 9, bt: 7, gk: 6.5, ck: 7 }, 8)       // LT 7,1; TH cần (8 − …)
    assert.deepEqual([a.status, a.missing], ['ok', ['th']])
    assert.equal(subjectScore(pol, { cc: 9, bt: 7, gk: 6.5, ck: 7, th: a.need }).final >= 8, true)
    assert.equal(subjectScore(pol, { cc: 9, bt: 7, gk: 6.5, ck: 7, th: +(a.need - 0.1).toFixed(1) }).final < 8, true)
    assert.equal(goalAnalysis({ ...L1, practice: { enabled: true, theoryCredits: 0, practiceCredits: 0 } }, {}, 4).status, 'invalid')
  })
  test('điểm tự nhập: chỉ nhận 0–10, không ghi đè điểm hệ thống', () => {
    assert.deepEqual(['7,5', '10', '0', '', '11', '-1', 'abc', null].map(manualScore), [7.5, 10, 0, null, null, null, null, null])
    assert.deepEqual(mergeScores(['cc', 'gk', 'ck'], { cc: 8, gk: null }, { cc: '2', gk: '6', ck: '99' }),
      { scores: { cc: 8, gk: 6, ck: null }, typed: ['gk'] })
  })
  test('đọc điểm của mình giống Bảng điểm: điểm giáo viên sửa ưu tiên hơn kết quả trắc nghiệm; quy chế đã cấu hình được dùng', () => {
    const subject = { id: 1, name: 'Toán', credits: 3 }
    const quizzes = [{ id: 11, subjectId: 1, title: 'Q1' }, { id: 12, subjectId: 1, title: 'Q2' }, { id: 13, subjectId: 2, title: 'Môn khác' }]
    const homeworks = [{ id: 21, subjectId: 1, title: 'BT1' }]
    const events = [{ type: 'quiz', subjectId: 1, refId: 11, score: 5 }, { type: 'quiz', subjectId: 1, refId: 12, score: 8 }, { type: 'homework', subjectId: 1, refId: 21 }]
    const cell = { quiz: { 11: 9 }, att: 10, gk: 6 }
    const ev = myEvaluation({ subject, quizzes, homeworks, events, cell })
    assert.equal(ev.scores.bt, 8.5)                       // (9 đã sửa + 8) / 2; BT1 chưa chấm
    assert.deepEqual([ev.gradedColumns, ev.countedCols.length], [2, 3])
    assert.deepEqual([ev.scores.cc, ev.scores.gk, ev.scores.ck], [10, 6, null])
    const policyDoc = { preset: 'L1', auto: false, weights: { cc: 10, bt: 20, gk: 20, ck: 50 } }
    const ev2 = myEvaluation({ subject, quizzes, homeworks, events, cell, policyDoc, columnsDoc: { counted: { 'q:12': 1 } } })
    assert.equal(ev2.eff.weights.ck, 50)
    assert.equal(ev2.scores.bt, 8)
    assert.equal(ev2.scores.cc, 10)                       // 60% điểm danh 10 + 40% tham gia (2/2 cột không tính điểm đã làm)
    assert.deepEqual(myEvaluation({ subject }).scores, { cc: null, bt: null, gk: null, ck: null, th: null })
  })
})

describe('Tiện ích – Ôn thi: môn học, mục giáo trình, kế hoạch', () => {
  const M = [
    { id: 1, subjectId: 1, type: 'slide', title: 'Slide – Chương 10' }, { id: 2, subjectId: 1, type: 'slide', title: 'Slide – Chương 2' },
    { id: 3, subjectId: 1, type: 'giaoTrinh', title: ' Giáo trình Toán ', url: '/uploads/a.pdf' }, { id: 4, subjectId: 2, type: 'giaoTrinh', title: 'Môn khác' },
    { id: 5, subjectId: 1, type: 'la', title: 'Loại lạ' }, { id: 6, subjectId: 1, type: 'slide', title: '  ' },
  ]
  test('nhóm theo loại (giáo trình trước), xếp theo số chương, chỉ lấy tài liệu của môn; môn không có tài liệu → rỗng', () => {
    const g = studyItems(1, M)
    assert.deepEqual(g.map(x => [x.type, x.items.map(i => i.title)]),
      [['giaoTrinh', ['Giáo trình Toán']], ['slide', ['Slide – Chương 2', 'Slide – Chương 10']], ['khac', ['Loại lạ']]])
    assert.equal(g[0].items[0].url, '/uploads/a.pdf')
    assert.deepEqual(studyItems(9, M), [])
  })
  test('kế hoạch gồm mục đang chọn và mục tự thêm; mỗi mục biết ngày được xếp', () => {
    const g = studyItems(1, M)
    const topics = planTopics(g, ['2', '5'], 'Chương 4 giáo trình\n\nSlide – Chương 10')
    assert.deepEqual(topics, ['Giáo trình Toán', 'Slide – Chương 10', 'Chương 4 giáo trình'])
    assert.deepEqual(topicDates(buildStudyPlan('2026-11-26', '2026-11-30', topics)),
      { 'Giáo trình Toán': '2026-11-26', 'Slide – Chương 10': '2026-11-27', 'Chương 4 giáo trình': '2026-11-28' })
    assert.deepEqual(planTopics([], [], ''), [])
  })
  test('chia môn cho ô chọn: sắp thi → học kỳ hiện tại → còn lại', () => {
    const subs = [{ id: 1, name: 'A', namHoc: '2025-2026', ky: 2 }, { id: 2, name: 'B', namHoc: '2026-2027', ky: 1 }, { id: 3, name: 'C' }, { id: 4, name: 'D' }]
    const g = subjectGroups(subs, [{ id: 9, subjectId: 3, date: '2026-12-10' }, { id: 8, subjectId: 4, date: '2026-12-01' }], '2026-11-27')
    assert.deepEqual(g.map(x => [x.label, x.items.map(s => s.id)]), [['Có lịch thi sắp tới', [4, 3]], ['Học kỳ hiện tại', [2]], ['Học phần khác', [1]]])
  })
  test('chuyển kế hoạch bản trước (theo mã lịch thi) sang theo môn', () => {
    const plan = [{ date: '2026-12-01', topics: ['a'], kind: 'study' }]
    assert.deepEqual(migratePlans({ 7: { plan, done: {} }, 99: { plan } }, [{ id: 7, subjectId: 3, date: '2026-12-05' }]),
      { 3: { plan, done: {}, planFor: '2026-12-05' } })
  })
})

describe('Tiện ích – Ghi chú nhanh', () => {
  const memory = (init = {}) => {
    const m = new Map(Object.entries(init))
    return { m, getItem: k => m.has(k) ? m.get(k) : null, setItem: (k, v) => m.set(k, String(v)), removeItem: k => m.delete(k) }
  }
  test('nội dung và trạng thái thanh nổi tách theo tài khoản', () => {
    globalThis.localStorage = memory()
    assert.equal(ownerOf({ uid: 'u1', username: 'a' }), 'u1'); assert.equal(ownerOf({ username: 'student' }), 'student')
    writeNote('sv-a', 'Ghi chú của A'); writePanel('sv-a', { open: true }); writePanel('sv-a', { pos: { x: 10, y: 90 } })
    assert.equal(readNote('sv-a'), 'Ghi chú của A'); assert.equal(readNote('sv-b'), '')
    assert.deepEqual(readPanel('sv-a'), { open: true, collapsed: false, pos: { x: 10, y: 90 } })
    assert.equal(readPanel('sv-b').open, false)
    assert.equal(globalThis.localStorage.m.get('st_scratchpad:sv-a'), JSON.stringify('Ghi chú của A'))
    delete globalThis.localStorage
  })
  test('trình duyệt không cho lưu: báo false nhưng nội dung đang gõ không mất', () => {
    globalThis.localStorage = { getItem: () => null, setItem: () => { throw new Error('đầy') }, removeItem: () => {} }
    assert.equal(writeNote('sv-c', 'x'), false); assert.equal(readNote('sv-c'), 'x')
    delete globalThis.localStorage
  })
  test('ghi chú dùng chung của bản trước chuyển cho người dùng máy gần nhất, không cho tài khoản đăng nhập sau', () => {
    const s = memory({ st_scratchpad: '"cũ"' })
    adoptLegacy(s, 'st_scratchpad', 'sv-a', 'sv-b')
    assert.deepEqual([...s.m], [['st_scratchpad:sv-a', '"cũ"']])
    const t = memory({ st_scratchpad: '"cũ"', 'st_scratchpad:sv-a': '"mới"' })
    adoptLegacy(t, 'st_scratchpad', null, 'sv-a')
    assert.deepEqual([...t.m], [['st_scratchpad:sv-a', '"mới"']])
  })
  test('tệp .txt: UTF-8 có BOM, xuống dòng CRLF, giữ nguyên tiếng Việt; tên tệp theo ngày giờ', () => {
    const bytes = new TextEncoder().encode(noteFileText('Ôn tập\nĐạo hàm\r\nhết'))
    assert.deepEqual([...bytes.slice(0, 3)], [0xEF, 0xBB, 0xBF])
    assert.equal(new TextDecoder('utf-8').decode(bytes), 'Ôn tập\r\nĐạo hàm\r\nhết')
    assert.equal(noteFileName(new Date(2026, 10, 7, 8, 5)), 'ghi-chu-2026-11-07-0805.txt')
  })
  test('thanh nổi luôn nằm trong khung, không đè thanh trên cùng, kể cả khổ hẹp', () => {
    const size = { w: 304, h: 260 }, view = { w: 320, h: 568 }
    assert.deepEqual(clampPos({ x: -50, y: 0 }, size, view), { x: 8, y: 66 })
    assert.deepEqual(clampPos({ x: 999, y: 999 }, size, view), { x: 8, y: 300 })
    assert.deepEqual(defaultPos({ w: 320, h: 260 }, { w: 1280, h: 800 }), { x: 944, y: 456 })
    assert.deepEqual(clampPos({ x: 100, y: 100 }, { w: 400, h: 700 }, view), { x: 8, y: 66 })
  })
})

// ── Trang Tổng quan theo vai trò (utils/dashboard.js) ──
import { blocksFor, collectionsFor, classesOn, classesAhead, examsAhead, quizzesToDo, topNews, graduationQueue, latestTheses, curriculumGaps, financeOverview } from '../utils/dashboard.js'

import { compareTodo } from '../utils/helpers.js'

describe('Thứ tự "cần làm trước" của deadline và bài tập', () => {
  const day = (n) => { const d = new Date(); d.setHours(12, 0, 0, 0); d.setDate(d.getDate() + n); return d.toISOString().slice(0, 10) }
  const ids = (list) => list.slice().sort(compareTodo).map(x => x.id)
  test('còn hạn gần nhất → quá hạn mới nhất → đã xong', () => {
    assert.deepEqual(ids([
      { id: 'xong-cũ', status: 'completed', dueDate: day(-40) },
      { id: 'trễ-cũ', status: 'pending', dueDate: day(-30) },
      { id: 'còn-9', status: 'pending', dueDate: day(9) },
      { id: 'xong-mới', status: 'completed', dueDate: day(20) },
      { id: 'trễ-mới', status: 'in_progress', dueDate: day(-2) },
      { id: 'hôm-nay', status: 'pending', dueDate: day(0) },
    ]), ['hôm-nay', 'còn-9', 'trễ-mới', 'trễ-cũ', 'xong-mới', 'xong-cũ'])
  })
  test('8 bài quá hạn không che bài còn hạn duy nhất trong 4 bài đầu', () => {
    const list = [...Array.from({ length: 8 }, (_, i) => ({ id: i, dueDate: day(-60 + i) })), { id: 'còn', dueDate: day(9) }]
    assert.equal(ids(list).slice(0, 4)[0], 'còn')
  })
  test('không có hạn: cuối nhóm chưa xong, trước nhóm quá hạn', () => {
    assert.deepEqual(ids([{ id: 'trễ', dueDate: day(-1) }, { id: 'trống', dueDate: '' }, { id: 'còn', dueDate: day(3) }]), ['còn', 'trống', 'trễ'])
  })
})

describe('Đề trắc nghiệm hết hạn với sinh viên (trang Trắc nghiệm, Môn học)', () => {
  const now = new Date('2026-12-10T12:00:00+07:00')
  const ex = (date) => ({ id: 1, quizId: 7, date, start: '08:00', end: '09:00' })
  test('đề thường theo hạn của đề', () => {
    assert.equal(quizOver({ id: 7, dueDate: '2026-12-09' }, [], now), true)
    assert.equal(quizOver({ id: 7, dueDate: '2026-12-10' }, [], now), false)
  })
  test('đề thi trực tuyến theo giờ thi, không theo hạn của đề', () => {
    assert.equal(quizOver({ id: 7, dueDate: '2026-12-01' }, [ex('2026-12-12')], now), false)
    assert.equal(quizOver({ id: 7, dueDate: '2026-12-30' }, [ex('2026-12-09')], now), true)
    assert.equal(quizOver({ id: 7, dueDate: '2026-12-01' }, [ex('2026-12-09'), ex('2026-12-12')], now), false)
    assert.equal(quizOver({ id: 7, dueDate: '2026-12-01', examLocked: true }, [], now), true)   // lịch thi của lớp khác
  })
  test('nhận ra đề thi trực tuyến', () => {
    assert.equal(isExamQuiz({ id: 7, examLocked: true }), true)
    assert.equal(isExamQuiz({ id: 7 }, [ex('2026-12-12')]), true)
    assert.equal(isExamQuiz({ id: 8 }, [ex('2026-12-12')]), false)
  })
})

describe('Dashboard theo vai trò', () => {
  test('mỗi vai trò chỉ đọc collection mình được đọc', () => {
    assert.deepEqual(collectionsFor('teacher'), [])
    assert.ok(!collectionsFor('student').includes('theses') && !collectionsFor('student').includes('curriculum'))
    assert.ok(!collectionsFor('finance').includes('graduationApps') && !collectionsFor('finance').includes('curriculum'))
    assert.ok(!collectionsFor('training').includes('tuition'))
    assert.ok(blocksFor('finance').includes('debtors') && !blocksFor('finance').includes('exams'))
    assert.ok(!blocksFor('student').includes('graduationQueue') && blocksFor('training').includes('graduationQueue'))
    assert.equal(blocksFor('lạ'), blocksFor('student'))
  })
  test('lịch học theo thứ và khoảng học kỳ; lịch thi trong 14 ngày', () => {
    const sch = [{ id: 1, day: 2, start: '09:00' }, { id: 2, day: 2, start: '07:00' }, { id: 3, day: 3, start: '07:00', endDate: '2026-01-01' }]
    assert.deepEqual(classesOn(sch, '2026-12-07').map(c => c.id), [2, 1])   // 07/12/2026 là Thứ Hai
    assert.equal(classesAhead(sch, '2026-12-07', 7).length, 1)
    const ex = [{ id: 1, date: '2026-12-10' }, { id: 2, date: '2026-12-30' }, { id: 3, date: '2026-12-01' }]
    assert.deepEqual(examsAhead(ex, '2026-12-07', 14).map(e => e.id), [1])
  })
  test('trắc nghiệm cần làm: đang mở, chưa nộp, chưa hết hạn', () => {
    const now = new Date('2026-12-07T12:00:00+07:00')
    const qz = [{ id: 1, dueDate: '2026-12-09' }, { id: 2, status: 'draft' }, { id: 3, status: 'closed' }, { id: 4, dueDate: '2026-12-01' }, { id: 5 }, { id: 6, dueDate: '2026-12-08' }]
    assert.deepEqual(quizzesToDo(qz, [{ quizId: 6, userId: 'u' }], 'u', now).map(q => q.id), [1, 5])
    assert.deepEqual(quizzesToDo(qz, [{ quizId: 6, userId: 'khác' }], 'u', now).map(q => q.id), [6, 1, 5])
  })
  test('tin tức, phiếu tốt nghiệp, khóa luận', () => {
    assert.deepEqual(topNews([{ id: 1, date: '2026-01-01' }, { id: 2, date: '2026-02-01' }, { id: 3, date: '2025-01-01', pinned: true }], 2).map(n => n.id), [3, 2])
    const g = graduationQueue([{ status: 'submitted', submittedAt: '1' }, { status: 'submitted', submittedAt: '2' }, { status: 'approved' }])
    assert.equal(g.count.submitted, 2); assert.equal(g.pending[0].submittedAt, '2'); assert.equal(g.total, 3)
    assert.deepEqual(latestTheses([{ id: 1, publishedAt: 'a' }, { id: 2, publishedAt: 'b' }], 1).map(t => t.id), [2])
  })
  test('CTĐT còn thiếu môn bắt buộc', () => {
    const prog = { id: 'p', name: 'CNTT', totalCredits: 3, modules: [{ id: 1, kind: 'required', courses: [{ code: 'A1', credits: 3 }, { code: 'B1', credits: 3 }] }] }
    const r = curriculumGaps([prog], [{ id: 1, code: 'a1', credits: 3 }])
    assert.equal(r[0].ok, false); assert.equal(r[0].missingCourses, 1)
  })
  test('tổng hợp học phí toàn trường', () => {
    const subs = [{ id: 1, credits: 3 }]
    const users = [{ uid: 'a', role: 'student', subjectIds: [1] }, { uid: 'b', role: 'student', subjectIds: [1] }, { uid: 't', role: 'teacher' }]
    const cfg = { pricePerCredit: 1000, dueDate: '2026-12-01' }
    const f = financeOverview(users, subs, cfg, { b: { payments: [{ amount: 3000 }] } }, 5, '2026-12-07')
    assert.equal(f.students, 2); assert.equal(f.total, 6000); assert.equal(f.paid, 3000); assert.equal(f.debt, 3000)
    assert.equal(f.debtors, 1); assert.equal(f.overdue, 1); assert.equal(f.top[0].s.uid, 'a'); assert.ok(f.configured)
    assert.equal(financeOverview(users, subs, {}, {}).configured, false)
  })
})
import { moneyShort } from '../utils/dashboard.js'
test('moneyShort: số tiền gọn cho ô hẹp', () => {
  assert.equal(moneyShort(7487500000), '7,49 tỷ')
  assert.equal(moneyShort(12500000), '12,5 triệu')
  assert.match(moneyShort(850000), /^850\.000 đ$/)
  assert.equal(moneyShort(0), '0 đ')
})

// ═════════ Việc ngoài kế hoạch tuần 9: nhập điểm cả lớp, đối chiếu xét tốt nghiệp, lọc trang quản trị ═════════
import { gridColumns, parseCell, parsePaste, pastePlan, nextCell } from '../utils/gradeGrid.js'
import { finalScoreFromGrades, gradeBreakdown, passedSubjects, auditAgainstCurriculum, pickProgram, diffApp, appendHistory, HISTORY_MAX } from '../utils/graduationAudit.js'
import { matchesText, filterUsers, usersToCSV, filterSubjects, subjectsToCSV, isExpiredUser, classOptions, sortByStudentId, NO_CLASS } from '../utils/adminFilter.js'

describe('bảng nhập điểm cả lớp (gradeGrid)', () => {
  const eff = (am, extra = {}) => ({ weights: { cc: 10, bt: 20, gk: 0, ck: 70 }, attendance: am, ...extra })
  test('cột theo quy chế của môn: trắc nghiệm, bài tập, chuyên cần, cuối kỳ', () => {
    const cols = gridColumns({ quizzes: [{ id: 1, title: 'Q1' }], homeworks: [{ id: 5, title: 'BT1' }], eff: eff({ method: 'score' }) })
    assert.deepEqual(cols.map(c => [c.kind, c.key]), [['quiz', 1], ['hw', 5], ['attData', 'score'], ['ck', null]])
  })
  test('giữa kỳ chỉ hiện khi có tỉ trọng; thực hành chỉ khi bật', () => {
    const cols = gridColumns({ eff: { ...eff({ method: 'score' }), weights: { cc: 10, bt: 10, gk: 20, ck: 60 }, practice: { enabled: true, practiceCredits: 1 } } })
    assert.deepEqual(cols.map(c => c.id), ['att.score', 'gk', 'ck', 'th'])
  })
  test('chuyên cần theo số buổi / theo số lần vắng', () => {
    assert.deepEqual(gridColumns({ eff: eff({ method: 'ratio', sessions: 15 }) }).map(c => c.id), ['att.present', 'ck'])
    assert.equal(gridColumns({ eff: eff({ method: 'ratio', sessions: 15 }) })[0].max, 15)
    assert.deepEqual(gridColumns({ eff: eff({ method: 'penalty' }) }).map(c => c.id), ['att.unexcused', 'att.excused', 'att.late', 'ck'])
  })
  test('môn hướng dẫn chỉ có một cột điểm tổng kết', () => {
    assert.deepEqual(gridColumns({ guided: true, quizzes: [{ id: 1, title: 'Q' }] }).map(c => c.id), ['ck'])
  })
  test('parseCell: dấu phẩy, ô trống, sai kiểu, ngoài khoảng', () => {
    assert.deepEqual(parseCell('8,5'), { ok: true, empty: false, value: 8.5 })
    assert.deepEqual(parseCell('  '), { ok: true, empty: true, value: '' })
    assert.equal(parseCell('abc').ok, false)
    assert.equal(parseCell('-1').ok, false)
    assert.equal(parseCell('10.5').ok, false)
    assert.equal(parseCell('10').ok, true)
    assert.equal(parseCell('3.5', { max: 15, integer: true }).ok, false)
    assert.equal(parseCell('16', { max: 15, integer: true }).ok, false)
  })
  test('parsePaste: tab/xuống dòng, bỏ dòng trống cuối do Excel', () => {
    assert.deepEqual(parsePaste('8\t9\r\n7\t6\r\n'), [['8', '9'], ['7', '6']])
    assert.deepEqual(parsePaste('5'), [['5']])
  })
  test('pastePlan: ghi từ ô đang chọn, bỏ ô sai, cắt phần vượt bảng', () => {
    const cols = [{ max: 10 }, { max: 10 }, { max: 10 }]
    const r = pastePlan([['8', 'x'], ['7', '6'], ['5', '4']], 0, 1, cols, 2)
    assert.deepEqual(r.edits, [{ row: 0, col: 1, value: 8 }, { row: 1, col: 1, value: 7 }, { row: 1, col: 2, value: 6 }])
    assert.deepEqual(r.rejected.map(x => [x.row, x.col]), [[0, 2]])
    assert.equal(r.clipped, true)
  })
  test('nextCell: Enter xuống, Shift+Enter lên, mũi tên, không vượt biên', () => {
    assert.deepEqual(nextCell({ row: 0, col: 2 }, 'Enter', false, 3, 4), { row: 1, col: 2 })
    assert.deepEqual(nextCell({ row: 1, col: 2 }, 'Enter', true, 3, 4), { row: 0, col: 2 })
    assert.equal(nextCell({ row: 2, col: 0 }, 'Enter', false, 3, 4), null)
    assert.equal(nextCell({ row: 0, col: 0 }, 'ArrowUp', false, 3, 4), null)
    assert.equal(nextCell({ row: 0, col: 0 }, 'Tab', false, 3, 4), null)
  })
})

describe('đối chiếu chương trình khung khi xét tốt nghiệp', () => {
  const curriculum = { name: 'CNTT', major: 'CNTT', totalCredits: 10, modules: [
    { id: 1, name: 'Bắt buộc', kind: 'required', courses: [{ code: 'MATH1', name: 'Toán 1', credits: 3 }, { code: 'PROG1', name: 'Lập trình 1', credits: 3 }, { code: 'DB1', name: 'CSDL', credits: 2 }] },
    { id: 2, name: 'Tự chọn', kind: 'elective', minCredits: 2, courses: [{ code: 'AI1', name: 'AI', credits: 2 }, { code: 'WEB1', name: 'Web', credits: 2 }] },
  ] }
  const subs = [{ id: 1, code: 'MATH1', credits: 3 }, { id: 2, code: 'PROG1', credits: 3 }, { id: 3, code: 'DB1', credits: 2 }, { id: 4, code: 'AI1', credits: 2 }]
  test('chỉ tính môn đạt từ 4,0; thiếu môn bắt buộc và tín chỉ', () => {
    const passed = passedSubjects(subs, { 1: 8, 2: 3.9, 3: null, 4: 7 })
    assert.deepEqual(passed.map(s => s.code), ['MATH1', 'AI1'])
    const a = auditAgainstCurriculum(curriculum, passed)
    assert.deepEqual(a.missing.map(c => c.code), ['PROG1', 'DB1'])
    assert.equal(a.earnedCredits, 5)
    assert.equal(a.shortageCredits, 5)
    assert.equal(a.ok, false)
  })
  test('môn được công nhận/miễn lấy tín chỉ từ chương trình khung và không trùng môn đã đạt', () => {
    const passed = passedSubjects(subs, { 1: 8, 2: 9, 3: 5, 4: 6 }, [{ code: 'math1' }, { code: 'WEB1' }], curriculum)
    assert.deepEqual(passed.filter(s => s.waived).map(s => s.code), ['WEB1'])
    const a = auditAgainstCurriculum(curriculum, passed)
    assert.equal(a.missing.length, 0)
    assert.equal(a.ok, true)
  })
  test('công nhận môn bắt buộc làm hết thiếu môn đó', () => {
    const a = auditAgainstCurriculum(curriculum, passedSubjects(subs, { 1: 8, 4: 7 }, [{ code: 'PROG1' }, { code: 'DB1' }], curriculum))
    assert.deepEqual(a.missing, [])
    assert.equal(a.earnedCredits, 10)
  })
  test('không có chương trình thì không đối chiếu; chọn chương trình theo ngành', () => {
    assert.equal(auditAgainstCurriculum(null, []), null)
    const progs = [{ id: 'a', major: 'Kế toán' }, { id: 'b', major: ' cntt ' }]
    assert.equal(pickProgram(progs, 'CNTT').id, 'b')
    assert.equal(pickProgram(progs, 'Luật').id, 'a')
    assert.equal(pickProgram([], 'x'), null)
  })
  test('điểm môn từ bảng điểm giáo viên nhập (cc, bt, ck…) và môn hướng dẫn', () => {
    const sub = { id: 9, code: 'X1', credits: 3 }
    const policy = { auto: false, weights: { cc: 10, bt: 20, gk: 0, ck: 70 }, dropLowest: 0, attendance: { method: 'score' }, practice: { enabled: false } }
    const hws = [{ id: 1, subjectId: 9, title: 'a' }]
    assert.equal(round1(finalScoreFromGrades({ subject: sub, cell: { attData: { score: 10 }, ck: 8, hw: { 1: 9 } }, policy, homeworks: hws })), 8.4)
    assert.equal(finalScoreFromGrades({ subject: sub, cell: { ck: 8 }, policy, homeworks: hws }), null)   // chưa đủ điểm
    const guided = { id: 8, code: 'KL', credits: 5 }
    if (isGuidedSubject(guided)) assert.equal(finalScoreFromGrades({ subject: guided, cell: { ck: 7 } }), 7)
  })
})

describe('lịch sử thay đổi phiếu xét tốt nghiệp', () => {
  const labels = { status: { approved: 'Đủ điều kiện', submitted: 'Đã nộp' }, certs: { english: 'Ngoại ngữ' } }
  test('liệt kê đúng những gì đổi', () => {
    const before = { status: 'submitted', credits: 120, gpa: '3.0', certs: { english: false }, review: '' }
    const after = { ...before, status: 'approved', credits: 125, certs: { english: true }, waived: [{ code: 'A1' }] }
    assert.deepEqual(diffApp(before, after, labels), ['Trạng thái: Đã nộp → Đủ điều kiện', 'Số TC tích lũy: 120 → 125', 'Chuẩn đầu ra Ngoại ngữ: đã có', 'Môn công nhận / điểm đối chiếu: (không) → A1'])
  })
  test('không đổi thì rỗng; giá trị số và chuỗi giống nhau coi là không đổi', () => {
    assert.deepEqual(diffApp({ credits: 120 }, { credits: '120' }), [])
  })
  test('appendHistory: thêm mục, bỏ qua khi không có thay đổi, giới hạn độ dài', () => {
    const now = new Date('2027-01-02T03:04:05Z')
    assert.deepEqual(appendHistory([], { by: 'ĐT', changes: ['a'] }, now), [{ at: '2027-01-02T03:04:05.000Z', by: 'ĐT', changes: ['a'] }])
    assert.deepEqual(appendHistory([{ at: 'x', by: 'y', changes: ['z'] }], { by: 'ĐT', changes: [] }, now), [{ at: 'x', by: 'y', changes: ['z'] }])
    const long = Array.from({ length: HISTORY_MAX }, (_, i) => ({ at: String(i), by: '', changes: ['c'] }))
    const out = appendHistory(long, { by: 'ĐT', changes: ['mới'] }, now)
    assert.equal(out.length, HISTORY_MAX)
    assert.equal(out.at(-1).changes[0], 'mới')
    assert.equal(out[0].at, '1')
  })
})

describe('tìm kiếm, lọc và xuất CSV trang quản trị (adminFilter)', () => {
  const users = [
    { uid: 'a', username: 'sv2601001', name: 'Nguyễn Văn Đạt', role: 'student', subjectIds: [1, 2], phone: '0901' },
    { uid: 'b', username: 'gvllct01', name: 'Trần Thị Bình', role: 'teacher', subjectIds: [], expiresAt: '2020-01-01' },
    { uid: 'c', username: 'daotao01', name: 'Phòng Đào Tạo', role: 'training' },
    { uid: 'd', username: 'admin01', name: 'Admin', role: 'admin', email: 'ad@x.vn' },
  ]
  const subs = [{ id: 1, code: 'MATH1', name: 'Toán 1', credits: 3, khoa: 'CNTT', namHoc: '2026-2027', ky: '1' }, { id: 2, code: 'LAW1', name: 'Pháp luật', credits: 2, khoa: 'Luật', namHoc: '2025-2026', ky: '2' }]
  test('matchesText không phân biệt hoa thường và dấu, đủ mọi từ khóa', () => {
    assert.equal(matchesText(['Nguyễn Văn Đạt'], 'dat nguyen'), true)
    assert.equal(matchesText(['Nguyễn Văn Đạt'], 'ĐẠT'), true)
    assert.equal(matchesText(['Nguyễn Văn Đạt'], 'dat tran'), false)
    assert.equal(matchesText([null, 'x'], ''), true)
  })
  test('lọc người dùng theo từ khóa, vai trò, trạng thái', () => {
    assert.deepEqual(filterUsers(users, { q: 'dat' }).map(u => u.uid), ['a'])
    assert.deepEqual(filterUsers(users, { q: 'ad@x' }).map(u => u.uid), ['d'])
    assert.deepEqual(filterUsers(users, { q: '0901' }).map(u => u.uid), ['a'])
    assert.deepEqual(filterUsers(users, { role: 'staff' }).map(u => u.uid), ['c'])
    assert.deepEqual(filterUsers(users, { status: 'expired' }, '2026-12-02').map(u => u.uid), ['b'])
    assert.deepEqual(filterUsers(users, { status: 'active' }, '2026-12-02').map(u => u.uid), ['a', 'c', 'd'])
    assert.deepEqual(filterUsers(users, { status: 'unassigned' }).map(u => u.uid), ['b', 'c', 'd'])
    assert.deepEqual(filterUsers(users, { role: 'student', q: 'tran' }), [])
  })
  test('lọc theo lớp: danh sách lớp, đúng lớp, chưa có lớp, sắp theo MSSV, CSV có cột lớp', () => {
    const sv = [
      { uid: 'x', username: 'sv2', name: 'B', role: 'student', className: 'CNTT22-10', studentId: '2206010', cohort: '2022-2026' },
      { uid: 'y', username: 'sv1', name: 'A', role: 'student', className: 'CNTT22-02', studentId: '2206002' },
      { uid: 'z', username: 'sv3', name: 'C', role: 'student', classId: 'cntt22-10', studentId: '2206001' },
      { uid: 'w', username: 'gv1', name: 'D', role: 'teacher' },
    ]
    assert.deepEqual(classOptions(sv), [['CNTT22-02', 1], ['CNTT22-10', 2]])
    assert.deepEqual(filterUsers(sv, { cls: 'CNTT22-10' }).map(u => u.uid), ['x', 'z'])
    assert.deepEqual(filterUsers(sv, { cls: NO_CLASS }).map(u => u.uid), ['w'])
    assert.deepEqual(sortByStudentId(filterUsers(sv, { cls: 'CNTT22-10' })).map(u => u.uid), ['z', 'x'])
    const lines = usersToCSV(filterUsers(sv, { cls: 'CNTT22-02' }), [], '2026-12-02').split('\r\n')
    assert.match(lines[0], /"MSSV","Lớp","Khóa"/)
    assert.match(lines[1], /"2206002","CNTT22-02"/)
  })
  test('usersToCSV giữ số 0 đầu của số điện thoại khi mở bằng Excel (L47)', () => {
    const row = usersToCSV([{ name: 'A', username: 'sv2401001', role: 'student', studentId: '2401001', phone: '0901234567' }], [], '2026-12-29').split('\r\n')[1]
    assert.ok(row.includes('"=""0901234567"""'), row)
    assert.ok(row.includes('"2401001"'), row)
    assert.ok(usersToCSV([{ name: 'B', role: 'student' }], [], '2026-12-29').split('\r\n')[1].split(',')[7] === '""')
  })
  test('isExpiredUser', () => { assert.equal(isExpiredUser({ expiresAt: '2020-01-01' }, '2026-01-01'), true); assert.equal(isExpiredUser({}, '2026-01-01'), false) })
  test('CSV người dùng đã lọc: tiêu đề, học phần, không có mật khẩu, chống công thức', () => {
    const csv = usersToCSV(filterUsers(users, { role: 'student' }), subs, '2026-12-02')
    const lines = csv.split('\r\n')
    assert.equal(lines.length, 2)
    assert.match(lines[0], /^"Họ tên","Tên đăng nhập","Vai trò"/)
    assert.match(lines[1], /sv2601001/)
    assert.match(lines[1], /Toán 1; Pháp luật/)
    assert.doesNotMatch(csv, /password|mật khẩu/i)
    assert.doesNotMatch(usersToCSV([{ name: '=HYPERLINK("x")', username: 'u', role: 'student' }], [], '2026-12-02').split('\r\n')[1], /^=/)
  })
  test('lọc học phần theo khoa, học kỳ, từ khóa; xuất CSV', () => {
    assert.deepEqual(filterSubjects(subs, { khoa: 'Luật' }).map(s => s.id), [2])
    assert.deepEqual(filterSubjects(subs, { term: '2026-2027|1' }).map(s => s.id), [1])
    assert.deepEqual(filterSubjects(subs, { q: 'phap luat' }).map(s => s.id), [2])
    const csv = subjectsToCSV(subs, { 1: 2 }).split('\r\n')
    assert.equal(csv.length, 3)
    assert.match(csv[1], /^"MATH1","Toán 1","3","CNTT","2026-2027","1","","2"$/)
  })
})

import { courseRows, setCourseOverride, studentTodo, isEvidenceUrl, isGradFile, NOTICE_TEMPLATES } from '../utils/graduationAudit.js'
import { GRAD_CERTS } from '../utils/constants.js'

// ═════════ Bản 2: điểm đối chiếu, việc cần bổ sung của sinh viên, minh chứng là file ═════════

describe('đối chiếu điểm từng môn khi xét tốt nghiệp (bản 2)', () => {
  const curriculum = { totalCredits: 8, modules: [
    { id: 1, name: 'Bắt buộc', kind: 'required', courses: [{ code: 'MATH1', name: 'Toán 1', credits: 3 }, { code: 'PROG1', name: 'Lập trình 1', credits: 3 }, { code: 'DB1', name: 'CSDL', credits: 2 }] },
  ] }
  const subs = [{ id: 1, code: 'MATH1', credits: 3 }, { id: 2, code: 'PROG1', credits: 3 }]
  test('điểm đối chiếu thay cho điểm bảng điểm: cao thì đạt, thấp thì chưa đạt', () => {
    const lowInGrades = passedSubjects(subs, { 1: 3, 2: 8 }, [{ code: 'MATH1', score: 6.5 }], curriculum)
    assert.deepEqual(lowInGrades.map(s => s.code).sort(), ['MATH1', 'PROG1'])
    const downgraded = passedSubjects(subs, { 1: 9, 2: 8 }, [{ code: 'MATH1', score: 3 }], curriculum)
    assert.deepEqual(downgraded.map(s => s.code), ['PROG1'])
  })
  test('điểm đối chiếu làm hết thiếu môn bắt buộc', () => {
    const a = auditAgainstCurriculum(curriculum, passedSubjects(subs, { 1: 8 }, [{ code: 'PROG1', score: 5 }, { code: 'DB1', score: 7 }], curriculum))
    assert.deepEqual(a.missing, [])
    assert.equal(a.earnedCredits, 8)
    assert.equal(a.ok, true)
  })
  test('courseRows: nguồn điểm, đạt hay chưa, lấy điểm cao nhất khi một mã mở nhiều lần', () => {
    const rows = courseRows(curriculum, [...subs, { id: 3, code: 'MATH1' }], { 1: 3.5, 2: 4, 3: 7 }, [{ code: 'DB1' }])
    const by = Object.fromEntries(rows.map(r => [r.code, r]))
    assert.equal(by.MATH1.grade, 7)
    assert.equal(by.MATH1.passed, true)
    assert.equal(by.MATH1.source, 'bangdiem')
    assert.equal(by.PROG1.passed, true)
    assert.equal(by.DB1.source, 'mien')
    assert.equal(by.DB1.passed, true)
    const none = courseRows(curriculum, subs, {}, [{ code: 'PROG1', score: 2 }]).find(r => r.code === 'PROG1')
    assert.equal(none.passed, false)
    assert.equal(none.source, 'doichieu')
  })
  test('setCourseOverride: nhập điểm, miễn, bỏ, điểm sai thì giữ nguyên', () => {
    const c = { code: 'MATH1', name: 'Toán 1', credits: 3 }
    let w = setCourseOverride([], c, { score: '7,5' })
    assert.deepEqual(w, [{ code: 'MATH1', name: 'Toán 1', credits: 3, score: 7.5 }])
    w = setCourseOverride(w, c, { score: '9' })
    assert.equal(w.length, 1)
    assert.equal(w[0].score, 9)
    assert.deepEqual(setCourseOverride(w, c, { score: 'abc' }), w)
    assert.deepEqual(setCourseOverride(w, c, { score: '11' }), w)
    assert.deepEqual(setCourseOverride(w, c, { waive: true }), [{ code: 'MATH1', name: 'Toán 1', credits: 3 }])
    assert.deepEqual(setCourseOverride(w, c, { score: '' }), [])
    assert.deepEqual(setCourseOverride(w, c, { clear: true }), [])
  })
  test('diffApp ghi cả điểm đối chiếu', () => {
    const d = diffApp({ waived: [] }, { waived: [{ code: 'math1', score: 7.5 }] })
    assert.deepEqual(d, ['Môn công nhận / điểm đối chiếu: (không) → MATH1=7.5'])
  })
})

describe('khối việc cần bổ sung của sinh viên (studentTodo)', () => {
  const full = { name: 'A', studentId: '1', className: 'L1', round: 'Đợt 1', credits: 120, gpa: '3.0', certs: { english: true, it: true, gdqp: true, gdtc: true },
    certEvidence: { english: 'https://x.vn/a', it: 'https://x.vn/b', gdqp: '/uploads/graduation/0123456789abcdef_gdqp.pdf', gdtc: 'https://x.vn/d' } }
  const keys = (t) => t.map(x => x.key)
  test('phiếu đủ thì không còn việc nào', () => {
    assert.deepEqual(studentTodo(full, null, { requiredCredits: 120, debt: 0 }, GRAD_CERTS), [])
  })
  test('thiếu thông tin, GPA thấp, thiếu tín chỉ, nợ học phí', () => {
    const t = studentTodo({ ...full, className: '', gpa: '1.5', credits: 100 }, null, { requiredCredits: 120, debt: 500000 }, GRAD_CERTS)
    assert.deepEqual(keys(t).sort(), ['credits-short', 'debt', 'fields', 'gpa-low'])
    assert.equal(t.find(x => x.key === 'credits-short').title.includes('20 tín chỉ'), true)
    assert.equal(t.find(x => x.key === 'debt').fix.page, 'tuition')
    assert.equal(t.find(x => x.key === 'gpa-low').fix.kind, 'contact')
  })
  test('chuẩn đầu ra: chưa có thì cảnh báo, có mà chưa minh chứng thì nhắc đính kèm', () => {
    const t = studentTodo({ ...full, certs: { english: false, it: true, gdqp: true, gdtc: true }, certEvidence: { ...full.certEvidence, it: '', english: '' } }, null, {}, GRAD_CERTS)
    assert.deepEqual(keys(t).sort(), ['cert-english', 'ev-it'])
    assert.equal(t.find(x => x.key === 'cert-english').fix.certKey, 'english')
  })
  test('phiếu bị yêu cầu bổ sung hiện ý kiến của Phòng Đào tạo', () => {
    const t = studentTodo(full, { status: 'needsFix', review: 'Thiếu chứng chỉ ngoại ngữ' }, {}, GRAD_CERTS)
    assert.equal(t[0].key, 'review')
    assert.equal(t[0].detail, 'Thiếu chứng chỉ ngoại ngữ')
    assert.deepEqual(studentTodo(full, { status: 'approved', review: 'ok' }, {}, GRAD_CERTS), [])
  })
  test('chưa khai số tín chỉ hoặc GPA', () => {
    assert.deepEqual(keys(studentTodo({ ...full, credits: '', gpa: '' }, null, {}, GRAD_CERTS)).sort(), ['credits-empty', 'gpa-empty'])
  })
})

describe('minh chứng xét tốt nghiệp: link hoặc file đã tải lên', () => {
  test('isGradFile chỉ nhận đúng đường dẫn thư mục graduation', () => {
    assert.equal(isGradFile('/uploads/graduation/0123456789abcdef_toeic.pdf'), true)
    assert.equal(isGradFile('/uploads/submissions/0123456789abcdef_toeic.pdf'), false)
    assert.equal(isGradFile('/uploads/graduation/../x.pdf'), false)
    assert.equal(isGradFile('javascript:alert(1)'), false)
    assert.equal(isGradFile(''), false)
  })
  test('isEvidenceUrl nhận http(s) và file đã tải lên, từ chối còn lại', () => {
    assert.equal(isEvidenceUrl('https://x.vn/a'), true)
    assert.equal(isEvidenceUrl('/uploads/graduation/0123456789abcdef_a.png'), true)
    for (const bad of ['javascript:alert(1)', 'data:text/html,x', '//x.vn/a', 'x.vn', 'ftp://x.vn', null]) assert.equal(isEvidenceUrl(bad), false, String(bad))
  })
  test('mẫu nhắc sinh viên có nội dung và không trùng khóa', () => {
    assert.ok(NOTICE_TEMPLATES.length >= 3)
    assert.equal(new Set(NOTICE_TEMPLATES.map(t => t.key)).size, NOTICE_TEMPLATES.length)
    assert.ok(NOTICE_TEMPLATES.every(t => t.text.length > 20 && t.text.length <= 600))
  })
})

describe('Bảng điểm toàn khóa (utils/transcript.js)', () => {
  const pol = { auto: false, preset: 'L3', weights: { cc: 10, bt: 0, gk: 30, ck: 60 }, dropLowest: 0,
    attendance: { method: 'score', sessions: 15, participation: 0 }, practice: { enabled: false } }
  const subjects = [
    { id: 1, code: 'IT101', name: 'Nhập môn', credits: 3, namHoc: '2024-2025', ky: 1, trangThai: 'da-ket-thuc' },
    { id: 2, code: 'IT102', name: 'Lập trình', credits: 4, namHoc: '2024-2025', ky: 1, trangThai: 'da-ket-thuc' },
    { id: 3, code: 'IT102', name: 'Lập trình (học lại)', credits: 4, namHoc: '2024-2025', ky: 2, trangThai: 'da-ket-thuc' },
    { id: 4, code: 'MTH101', name: 'Giải tích', credits: 3, namHoc: '2024-2025', ky: 2, trangThai: 'da-ket-thuc' },
    { id: 5, code: 'IT401', name: 'Đang học', credits: 3, namHoc: '2026-2027', ky: 1, trangThai: 'dang-hoc' },
  ]
  const policies = { 1: pol, 2: pol, 3: pol, 4: pol, 5: pol }
  const cells = {
    1: { att: 10, gk: 9, ck: 9 },      // 9,1 → A (4,0)
    2: { att: 5, gk: 2, ck: 3 },       // 2,9 → F
    3: { att: 8, gk: 7, ck: 7 },       // 7,1 → B (3,0): học lại đạt
    4: { att: 8, gk: 3, ck: 3 },       // 3,5 → F
    5: { att: 9, gk: 8 },              // chưa thi cuối kỳ
  }
  const t = buildTranscript({ subjects, cells, enrolledIds: [5], policies })

  test('điểm học phần theo quy chế, điểm chữ', () => {
    const r = Object.fromEntries(t.rows.map(x => [x.id, x]))
    assert.equal(r[1].final, 9.1); assert.equal(r[1].letter, 'A')
    assert.equal(r[2].final, 2.9); assert.equal(r[2].status, 'chua-dat')
    assert.equal(r[3].final, 7.1); assert.equal(r[3].letter, 'B')
    assert.equal(r[5].final, null); assert.equal(r[5].status, 'dang-hoc')
  })
  test('tín chỉ tích lũy chỉ tính môn đạt, môn học lại lấy lần cao nhất', () => {
    assert.equal(t.earnedCredits, 3 + 4)
    assert.deepEqual(t.failed, ['MTH101'])
    assert.equal(t.inProgressCredits, 3)
  })
  test('L48: môn đang học chỉ đếm môn chưa có điểm đạt, không đếm mọi môn được gán', () => {
    assert.equal(subjects.length, 5)            // 5 môn được gán (cách đếm cũ của trang Hồ sơ)
    assert.equal(t.inProgressCount, 1)          // chỉ IT401 đang học
    assert.equal(t.inProgressCredits, 3)
  })
  test('GPA hệ 4 trọng số tín chỉ trên môn đã đạt, 2 chữ số', () => {
    assert.equal(t.gpa, ((4 * 3 + 3 * 4) / 7).toFixed(2))      // 3.43
  })
  test('nhóm theo học kỳ, chưa có môn hoàn thành thì GPA rỗng', () => {
    assert.deepEqual(t.terms.map(x => x.key), ['2024-2025|1', '2024-2025|2', '2026-2027|1'])
    assert.equal(t.terms[2].gpa, null)
    assert.deepEqual(transcriptSummary([]), { earnedCredits: 0, gpa: null, inProgressCredits: 0, inProgressCount: 0, failed: [] })
  })
  test('môn trong bảng điểm nhưng không còn trong danh sách học phần thì bỏ qua', () => {
    const x = buildTranscript({ subjects, cells: { 99: { ck: 9 } }, policies })
    assert.equal(x.rows.length, 0)
  })
})

describe('Học phí chỉ tính học phần đang học', () => {
  test('sinh viên đã học xong (subjectIds là học phần đã kết thúc) không phát sinh học phí', () => {
    const subjects = [{ id: 1, credits: 3, trangThai: 'da-ket-thuc' }, { id: 2, credits: 4, trangThai: 'dang-hoc' }, { id: 3, credits: 2 }]
    const cfg = { pricePerCredit: 100 }
    assert.deepEqual(tuitionLines({ subjectIds: [1, 2, 3] }, subjects, cfg).map(l => l.subjectId), [2, 3])
    assert.equal(tuitionLines({ subjectIds: [1] }, subjects, cfg).length, 0)
  })
  test('khoản học lại và nợ kỳ trước (charges) cộng vào học phí phải nộp, không có thì không nợ', () => {
    const subjects = [{ id: 1, credits: 3, trangThai: 'da-ket-thuc' }]
    const cfg = { pricePerCredit: 100, dueDate: '2026-12-30' }
    const st = { subjectIds: [1] }
    assert.equal(tuitionSummary(st, subjects, cfg, {}, '2026-12-02').status, 'none')
    const acc = { charges: [{ kind: 'hoc-lai', code: 'IT104', name: 'CTDL', credits: 3, theory: 3, practice: 0, amount: 300 },
                            { kind: 'no-cu', name: 'Học phí HK2', amount: 500 }, { kind: 'no-cu', amount: 0 }], payments: [{ amount: 200 }] }
    const s = tuitionSummary(st, subjects, cfg, acc, '2026-12-02')
    assert.deepEqual(s.lines.map(l => [l.kind, l.code, l.amount]), [['hoc-lai', 'IT104', 300], ['no-cu', '', 500]])
    assert.equal(s.credits, 3); assert.equal(s.total, 800); assert.equal(s.debt, 600); assert.equal(s.status, 'partial')
    assert.equal(tuitionSummary(st, subjects, {}, acc, '2026-12-02').status, 'partial')   // chưa đặt đơn giá vẫn hiện khoản nợ đã ghi
  })
})

// ── PWA tối thiểu ([D3] mục 17): manifest, service worker, nhắc deadline ──
describe('PWA – nhắc deadline khi trang đang mở', () => {
  const subjects = [{ id: 's1', name: 'Giải tích 1' }]
  // Số ngày còn lại giả lập theo ngày hạn, không phụ thuộc đồng hồ máy chạy test
  const days = { '2026-12-03': -1, '2026-12-04': 0, '2026-12-05': 1, '2026-12-06': 2 }
  const daysUntil = (s) => days[s]
  const dl = (id, dueDate, extra = {}) => ({ id, title: 'Bài ' + id, dueDate, subjectId: 's1', status: 'pending', ...extra })

  test('chỉ nhắc mốc hôm nay và ngày mai; bỏ quá hạn, còn xa, đã hoàn thành, thiếu hạn', () => {
    assert.equal(remindLevel(0), 'today'); assert.equal(remindLevel(1), 'tomorrow')
    assert.equal(remindLevel(-1), null); assert.equal(remindLevel(2), null)
    const list = [dl('a', '2026-12-03'), dl('b', '2026-12-05'), dl('c', '2026-12-04'), dl('d', '2026-12-06'),
      dl('e', '2026-12-04', { status: 'completed' }), dl('f', '')]
    const r = dueReminders(list, subjects, [], daysUntil)
    assert.deepEqual(r.map(x => [x.id, x.level]), [['c', 'today'], ['b', 'tomorrow']])   // gần hạn trước
    assert.equal(r[0].body, 'Giải tích 1 · Đến hạn hôm nay')
    assert.equal(r[0].key, 'c:today:2026-12-04')
  })

  test('mỗi mốc nhắc một lần; đổi hạn hoặc sang mốc "hôm nay" thì nhắc lại', () => {
    const d = dl('a', '2026-12-05')
    const sent = [reminderKey(d, 'tomorrow')]
    assert.equal(dueReminders([d], subjects, sent, daysUntil).length, 0)
    assert.equal(dueReminders([{ ...d, dueDate: '2026-12-04' }], subjects, sent, daysUntil)[0].level, 'today')
    assert.equal(dueReminders([d], subjects, new Set(sent), daysUntil).length, 0)       // nhận cả Set
  })

  test('gộp nhiều deadline thành một thông báo, tối đa 3 dòng tên', () => {
    assert.equal(reminderMessage([]), null)
    const one = dueReminders([dl('a', '2026-12-04')], subjects, [], daysUntil)
    assert.deepEqual(reminderMessage(one), { title: 'Deadline: Bài a', body: 'Giải tích 1 · Đến hạn hôm nay' })
    const many = dueReminders(['a', 'b', 'c', 'd', 'e'].map(id => dl(id, '2026-12-05')), subjects, [], daysUntil)
    const m = reminderMessage(many)
    assert.equal(m.title, '5 deadline sắp đến hạn')
    assert.equal(m.body.split('\n').length, 4)
    assert.match(m.body, /… và 2 deadline khác$/)
  })

  test('bỏ khóa của deadline đã bị xóa khỏi danh sách', () => {
    assert.deepEqual(pruneSent(['a:today:x', 'zz:tomorrow:y', 7], [dl('a', 'x'), dl(7, 'y')]), ['a:today:x', 7])
    assert.deepEqual(pruneSent(undefined, []), [])
  })
})

describe('PWA – manifest và service worker', () => {
  const pub = (f) => new URL('../public/' + f, import.meta.url)
  test('manifest đủ trường để cài lên màn hình, biểu tượng có thật', () => {
    const m = JSON.parse(readFileSync(pub('manifest.json'), 'utf8'))
    assert.equal(m.display, 'standalone'); assert.equal(m.start_url, './'); assert.ok(m.name && m.short_name)
    const sizes = m.icons.map(i => i.sizes + ':' + i.purpose)
    assert.ok(sizes.includes('192x192:any') && sizes.includes('512x512:any') && sizes.includes('512x512:maskable'))
    for (const i of m.icons) {
      const png = readFileSync(pub(i.src))
      assert.equal(png.readUInt32BE(16) + 'x' + png.readUInt32BE(20), i.sizes, i.src)   // kích thước thật trong đầu tệp PNG
    }
    const html = readFileSync(new URL('../index.html', import.meta.url), 'utf8')
    assert.match(html, /<link rel="manifest" href="manifest.json"/)
    assert.match(html, /<link rel="apple-touch-icon" href="apple-touch-icon.png"/)
  })

  test('service worker không chặn yêu cầu mạng và không lưu đệm (tránh giữ bản cũ sau khi triển khai)', () => {
    const sw = readFileSync(pub('sw.js'), 'utf8').replace(/\/\/.*$/gm, '')
    assert.doesNotMatch(sw, /addEventListener\(\s*['"]fetch['"]/)
    assert.doesNotMatch(sw, /caches\./)
    assert.match(sw, /notificationclick/)
  })
})

// ── Tin tức và Thông báo: quyền đăng, kho lưu trữ ──
import { scopeOf, postScopes, canEditItem, authorLabel, attachmentError, archiveList, searchNews } from '../utils/notices.js'

describe('notices – quyền đăng và lưu trữ', () => {
  const gv = { uid: 'g1', role: 'teacher', name: 'Cô A' }
  test('giáo viên chỉ đăng khi được phân công', () => {
    assert.deepEqual(postScopes(gv), [])
    assert.deepEqual(postScopes({ ...gv, postScopes: ['school', 'la'] }), ['school'])
    assert.deepEqual(postScopes({ role: 'finance' }), ['finance'])
    assert.deepEqual(postScopes({ role: 'training' }), ['training'])
    assert.deepEqual(postScopes({ role: 'student', postScopes: ['school'] }), [])
    assert.equal(postScopes({ role: 'admin' }).length, 3)
    assert.deepEqual(postScopes(null), [])
  })
  test('sửa/xóa theo lĩnh vực; giáo viên chỉ bài của mình; tin cũ là thông báo chung', () => {
    assert.equal(scopeOf({ id: 1 }), 'school')
    assert.equal(canEditItem({ role: 'finance' }, { scope: 'finance' }), true)
    assert.equal(canEditItem({ role: 'finance' }, { scope: 'training' }), false)
    assert.equal(canEditItem({ role: 'training' }, { id: 1 }), false)
    assert.equal(canEditItem({ role: 'admin' }, { id: 1 }), true)
    const g = { ...gv, postScopes: ['school'] }
    assert.equal(canEditItem(g, { scope: 'school', authorUid: 'g1' }), true)
    assert.equal(canEditItem(g, { scope: 'school', authorUid: 'g2' }), false)
    assert.equal(authorLabel({ role: 'finance', name: 'X' }), 'Phòng Tài chính')
    assert.equal(authorLabel(gv), 'Cô A')
  })
  test('tệp đính kèm: loại, dung lượng, số lượng', () => {
    assert.equal(attachmentError({ name: 'a.PDF', size: 10 }), '')
    assert.match(attachmentError({ name: 'a.exe', size: 10 }), /PDF/)
    assert.match(attachmentError({ name: 'a.pdf', size: 11 * 1024 * 1024 }), /10 MB/)
    assert.match(attachmentError({ name: 'a.pdf', size: 1 }, 5), /tối đa 5/)
  })
  test('kho lưu trữ gom tệp của mọi tin, lọc theo năm, lĩnh vực, từ khóa', () => {
    const news = [
      { id: 1, title: 'Học phí', scope: 'finance', date: '2025-05-01', attachments: [{ url: 'u1', name: 'cv-01.pdf' }] },
      { id: 2, title: 'Khảo sát', date: '2026-01-02', attachments: [{ url: 'u2', name: 'ks.pdf' }] },
      { id: 3, title: 'Tin cũ không tệp' },
    ]
    assert.deepEqual(archiveList(news).map(x => x.url), ['u2', 'u1'])
    assert.deepEqual(archiveList(news, { year: '2025' }).map(x => x.url), ['u1'])
    assert.deepEqual(archiveList(news, { scope: 'school' }).map(x => x.url), ['u2'])
    assert.deepEqual(archiveList(news, { q: 'học phí' }).map(x => x.url), ['u1'])
  })
})

// ── Liên hệ: nút ở các trang và chọn sẵn nơi nhận ──
import { canContactKind, ownBox, resolveIntent, addFiles } from '../utils/contact.js'

test('liên hệ: nút chỉ hiện với vai trò gửi được, hộp thư theo vai trò', () => {
  assert.equal(canContactKind('student', 'teacher'), true)
  assert.equal(canContactKind('teacher', 'teacher'), false)
  assert.equal(canContactKind('teacher', 'training'), true)
  assert.equal(canContactKind('finance', 'training'), false)
  assert.equal(canContactKind('admin', 'admin'), false)
  assert.equal(canContactKind('student', 'school'), false)
  assert.equal(ownBox({ role: 'student', uid: 's' }), null)
  assert.equal(ownBox({ role: 'teacher', uid: 't' }), 't')
  assert.equal(ownBox({ role: 'finance', uid: 'f' }), 'finance')
})

test('liên hệ: chọn đúng giảng viên theo môn, báo khi môn chưa có giảng viên', () => {
  const boxes = [{ box: 'training', kind: 'unit', canSend: true, subjectIds: [] },
    { box: 'old', kind: 'teacher', canSend: false, subjectIds: [1] }, { box: 'gv', kind: 'teacher', canSend: true, subjectIds: [1] }]
  assert.equal(resolveIntent({ to: 'teacher', subjectId: '1' }, boxes).box, 'gv')
  assert.equal(resolveIntent({ to: 'training' }, boxes).box, 'training')
  assert.equal(resolveIntent({ box: 'old' }, boxes).box, 'old')
  assert.match(resolveIntent({ to: 'teacher', subjectId: 2 }, boxes).notice, /chưa có giảng viên/)
  assert.deepEqual(resolveIntent(null, boxes), { box: null, notice: '' })
})

test('liên hệ: lọc tệp đính kèm theo định dạng, dung lượng, số lượng', () => {
  const f = (name, size = 10) => ({ name, size })
  assert.equal(addFiles([], [f('a.PNG'), f('b.pdf')]).files.length, 2)
  assert.match(addFiles([], [f('a.exe')]).error, /định dạng/)
  assert.match(addFiles([], [f('a.png', 11 * 1024 * 1024)]).error, /10MB/)
  assert.equal(addFiles([], Array.from({ length: 7 }, (_, i) => f(i + '.jpg'))).files.length, 5)
})

describe('Học phần chưa đến kỳ (việc 8 tuần 11)', () => {
  const cur = { start: 2026, ky: 1, namHoc: '2026-2027' }
  const subs = [
    { id: 1, code: 'A', credits: 3, namHoc: '2025-2026', ky: 2, trangThai: 'da-ket-thuc' },
    { id: 2, code: 'B', credits: 3, namHoc: '2026-2027', ky: 1, trangThai: 'dang-hoc' },
    { id: 3, code: 'C', credits: 3, namHoc: '2026-2027', ky: 2, trangThai: 'ke-hoach' },
    { id: 4, code: 'D', credits: 3, namHoc: '2027-2028', ky: 1, trangThai: 'ke-hoach' },
    { id: 5, code: 'E', credits: 3 },
    { id: 6, code: 'F', credits: 3, trangThai: 'ke-hoach' },
  ]
  test('xác định theo học kỳ; chưa gắn năm học thì theo trạng thái', () => {
    assert.deepEqual(subs.filter(s => isUpcoming(s, cur)).map(s => s.id), [3, 4, 6])
    assert.equal(isUpcoming(subs[2], { start: 2026, ky: 2, namHoc: '2026-2027' }), false)   // sang học kỳ 2 thì mở, không cần sửa dữ liệu
  })
  test('ô chọn môn và bảng điểm giáo viên bỏ học phần chưa đến kỳ, giữ môn của mục đang sửa', () => {
    assert.deepEqual(openedSubjects(subs, null, cur).map(s => s.id), [1, 2, 5])
    assert.deepEqual(openedSubjects(subs, 4, cur).map(s => s.id), [1, 2, 4, 5])
  })
  test('bảng điểm sinh viên không ghi "Đang học" cho học phần chưa đến kỳ, đã có điểm thì vẫn giữ', () => {
    const t = buildTranscript({ subjects: subs, enrolledIds: [2, 3, 4], cur })
    assert.deepEqual(t.rows.map(r => r.id), [2])
    assert.equal(t.inProgressCredits, 3)
    const early = buildTranscript({ subjects: subs, cells: { 3: { att: 8, gk: 8, ck: 8 } }, cur })
    assert.equal(early.rows.length, 1)
  })
})

describe('Điểm thành phần ở Bảng điểm sinh viên (việc 6 tuần 11)', () => {
  const subjects = [{ id: 1, code: 'A', name: 'A', credits: 3, namHoc: '2024-2025', ky: 1 }, { id: 2, code: 'B', name: 'B', credits: 3, namHoc: '2024-2025', ky: 1, guided: true }]
  const pol = { auto: false, preset: 'L3', weights: { cc: 10, bt: 20, gk: 20, ck: 50 }, dropLowest: 0, attendance: { method: 'score', participation: 0 }, practice: { enabled: false } }
  const homeworks = [{ id: 7, subjectId: 1, title: 'BT' }]
  const run = (cell, policy = pol) => buildTranscript({ subjects, cells: { 1: cell }, policies: { 1: policy }, homeworks }).rows[0]
  const sum = (d) => Math.round(d.parts.reduce((s, p) => s + p.weight / 100 * p.score, 0) * 10) / 10

  test('đủ điểm: bốn thành phần, tỉ lệ cộng 100%, tính lại ra đúng điểm tổng kết', () => {
    const r = run({ att: 9, hw: { 7: 8 }, gk: 7, ck: 6 })
    assert.deepEqual(r.detail.parts.map(p => [p.key, p.weight, p.score]), [['cc', 10, 9], ['bt', 20, 8], ['gk', 20, 7], ['ck', 50, 6]])
    assert.equal(sum(r.detail), r.final)
  })
  test('thiếu điểm cuối kỳ: vẫn hiện phần đã có, chưa có điểm tổng kết', () => {
    const r = run({ att: 9, hw: { 7: 8 }, gk: 7 })
    assert.equal(r.final, null); assert.equal(r.detail.parts.find(p => p.key === 'ck').score, null)
  })
  test('học phần có thực hành: trả thêm điểm thực hành và số tín chỉ hai phần', () => {
    const r = run({ att: 8, hw: { 7: 8 }, gk: 8, ck: 8, th: 6 }, { ...pol, practice: { enabled: true, theoryCredits: 2, practiceCredits: 1 } })
    assert.deepEqual(r.detail.practice, { theoryCredits: 2, practiceCredits: 1, score: 6 })
    assert.equal(r.final, 7.3)
  })
  test('học phần chưa được nhập điểm thì không có phần thành phần', () => {
    const t = buildTranscript({ subjects, enrolledIds: [1] })
    assert.equal(t.rows[0].detail, null)
  })
})

describe('Tỉ lệ và điểm tổng kết khớp Quy chế điểm và Bảng điểm giáo viên (lỗi GEN101, 20/12/2026)', () => {
  const sub = { id: 1, code: 'GEN101', name: 'GEN101', credits: 3 }
  const policy = { ...defaultPolicy(sub), preset: 'L3', auto: true }
  const homeworks = [1, 2, 3, 4].map(id => ({ id, subjectId: 1, title: 'BT' + id }))
  const quizzes = [{ id: 11, subjectId: 1, title: 'TN1' }, { id: 12, subjectId: 1, title: 'TN2', status: 'closed' }, { id: 13, subjectId: 1, title: 'Nháp', status: 'draft' }]
  const cell = { att: 9, gk: 6, ck: 7, hw: { 1: 8, 2: 9, 3: 7, 4: 10 } }
  const events = [{ type: 'quiz', subjectId: 1, refId: 11, score: 5 }]
  const all = { subject: sub, policy, quizzes, homeworks, cell }
  const weights = (d) => Object.fromEntries(d.parts.map(p => [p.key, p.weight]))
  const teacher = (input, columnsDoc = null) => myEvaluation({ subject: input.subject, policyDoc: input.policy, columnsDoc, quizzes, homeworks, cell: input.cell, events: input.events })

  test('cột chưa có điểm vẫn tính vào tỉ lệ; đề nháp không thành cột', () => {
    assert.equal(subjectColumns(1, quizzes, homeworks).length, 6)
    const d = gradeBreakdown(all)
    assert.deepEqual(weights(d), { cc: 4, bt: 35, gk: 11, ck: 50 })
    assert.deepEqual(weights(d), effectivePolicy(policy, 6).weights)
    assert.equal(d.parts.find(p => p.key === 'bt').score, 9)      // bỏ 1 bài thấp nhất, cột chưa có điểm không tính là 0
  })
  test('điểm trắc nghiệm chính thức vào điểm sinh viên như Bảng điểm giáo viên; điểm sửa tay được ưu tiên', () => {
    const d = gradeBreakdown({ ...all, events })
    assert.equal(d.final, teacher({ ...all, events }).result.final)
    assert.equal(d.parts.find(p => p.key === 'bt').score, 8.5)
    const fixed = gradeBreakdown({ ...all, events, cell: { ...cell, quiz: { 11: 10 } } })
    assert.equal(fixed.parts.find(p => p.key === 'bt').score, 9.25)
  })
  test('cột chuyên cần: bài đã nộp chưa chấm vẫn là đã làm', () => {
    const colDoc = { counted: { 'hw:1': 1 } }
    const input = { ...all, policy: { ...policy, attendance: { method: 'score', participation: 50 } }, cell: { att: 10, gk: 6, ck: 7, hw: { 1: 8 } },
      events: [{ type: 'homework', subjectId: 1, refId: 2 }] }
    const d = gradeBreakdown({ ...input, colDoc })
    assert.deepEqual(d.parts.map(p => p.score), [6, 8, 6, 7])      // đã làm 1/5 cột chuyên cần: 50% × 10 + 50% × 2
    assert.equal(d.final, teacher(input, colDoc).result.final)
  })
  test('chưa cột nào có điểm: chưa có điểm tổng kết, không bỏ thành phần bài tập', () => {
    const d = gradeBreakdown({ ...all, cell: { att: 9, gk: 6, ck: 7 } })
    assert.equal(d.final, null)
    assert.equal(weights(d).bt, 35)
  })
  test('bảng điểm toàn khóa dùng cùng kết quả; mới làm trắc nghiệm cũng hiện thành phần', () => {
    const t = buildTranscript({ subjects: [sub], cells: { 1: cell }, policies: { 1: policy }, quizzes, homeworks, events })
    assert.equal(t.rows[0].final, gradeBreakdown({ ...all, events }).final)
    const only = buildTranscript({ subjects: [sub], enrolledIds: [1], quizzes, homeworks, events })
    assert.equal(only.rows[0].detail.parts.find(p => p.key === 'bt').score, 5)
  })
})

describe('khóa luận nhiều sinh viên', () => {
  const members = [{ uid: 'a', studentId: '2201001', name: 'An' }, { uid: 'b', studentId: '2199001', name: 'Bình' }]
  test('lưu người đầu nhóm vào các trường cũ, giữ đủ danh sách', () => {
    const f = memberFields(members)
    assert.deepEqual([f.studentUid, f.studentName, f.studentId, f.members.length], ['a', 'An', '2201001', 2])
    assert.equal(thesisNames(f), 'An, Bình')
    assert.ok(isThesisMember(f, 'b'))
    assert.ok(!isThesisMember(f, 'c'))
  })
  test('khóa luận cũ không có members vẫn đọc được', () => {
    assert.deepEqual(thesisMembers({ studentName: 'Cũ', studentId: '1' }), [{ uid: '', studentId: '1', name: 'Cũ' }])
    assert.deepEqual(thesisMembers({}), [])
    assert.ok(!isThesisMember({ studentName: 'Cũ' }, ''))
  })
})

describe('khóa luận đã hoàn thành', () => {
  test('theo ngày bảo vệ, không có ngày thì theo năm đã qua', () => {
    const today = '2026-12-15'
    assert.ok(isThesisCompleted({ defenseDate: '2026-06-10', year: 2026 }, today))
    assert.ok(isThesisCompleted({ defenseDate: today }, today))
    assert.ok(!isThesisCompleted({ defenseDate: '2027-01-05', year: 2026 }, today))
    assert.ok(isThesisCompleted({ year: 2025 }, today))
    assert.ok(!isThesisCompleted({ year: 2026 }, today))
    assert.ok(!isThesisCompleted({}, today))
  })
})

// ── Chuông thông báo: tin nhắn Liên hệ vào danh sách, số đếm khớp danh sách ──
import { chatNotifications, mergeNotifications, countUnread, markSeen, tabTitle, notifTime } from '../utils/notifications.js'

test('chuông: tin nhắn chưa đọc thành dòng thông báo, bấm mở đúng cuộc trò chuyện', () => {
  const NOW = 1_800_000_000_000
  const ts = NOW / 1000 - 300
  const list = chatNotifications({ nowMs: NOW, total: 3,
    boxes: [{ box: 'training', name: 'Phòng Đào tạo', unread: 1, last: { text: 'Đã nhận hồ sơ', ts } }, { box: 'finance', name: 'Phòng Tài chính', unread: 0, last: { text: 'x', ts } }],
    threads: [{ thread: 'u9', name: 'Nguyễn An', unread: 2, last: { text: '', ts } }] })
  assert.equal(list.length, 2)
  const b = list.find(n => n.id === 'chat-box-training'), t = list.find(n => n.id === 'chat-thread-u9')
  assert.deepEqual(b.intent, { box: 'training' }); assert.equal(b.page, 'contact')
  assert.match(b.title, /Phòng Đào tạo/); assert.equal(b.desc, 'Đã nhận hồ sơ'); assert.equal(b.time, '5 phút trước')
  assert.deepEqual(t.intent, { thread: 'u9' }); assert.match(t.desc, /tệp đính kèm.*2 tin chưa đọc/)
})

test('chuông: phần chênh giữa số đếm máy chủ và danh sách gom vào một dòng chung', () => {
  const list = chatNotifications({ total: 4, threads: [{ thread: 'a', name: 'A', unread: 1, last: null }] })
  assert.equal(list.length, 2)
  const other = list.find(n => n.id === 'chat-other')
  assert.equal(other.unread, 3); assert.equal(other.intent, null)
  assert.deepEqual(chatNotifications({ total: 0 }), [])
  assert.equal(chatNotifications({ total: 2 })[0].id, 'chat-other')   // danh sách lỗi/rỗng mà vẫn có tin chưa đọc
})

test('chuông: số đếm = số dòng chưa đọc; mở chuông chỉ xóa thông báo thường, không xóa tin nhắn', () => {
  const base = [{ id: 'dl-1', sort: 0 }, { id: 'dl-2', sort: 1 }]
  const chat = chatNotifications({ total: 1, threads: [{ thread: 'a', name: 'A', unread: 1, last: { text: 'hi', ts: 1 } }] })
  const all = mergeNotifications(base, chat)
  assert.equal(all[0].id, 'chat-thread-a')                 // tin nhắn đứng đầu
  assert.equal(countUnread(all, []), 3)
  const seen = markSeen([], all)
  assert.deepEqual(seen, ['dl-1', 'dl-2'])
  assert.equal(countUnread(all, seen), 1)                  // còn tin nhắn
  assert.equal(countUnread(mergeNotifications(base, []), seen), 0)   // đọc xong tin nhắn thì hết
  assert.deepEqual(markSeen(['dl-1', 'cu'], all), ['dl-1', 'dl-2'])  // id cũ không còn bị bỏ
})

test('chuông: tiêu đề tab dùng cùng số đếm; thời gian ngắn gọn', () => {
  assert.equal(tabTitle('StudyTask', 0), 'StudyTask')
  assert.equal(tabTitle('StudyTask', 3), '(3) StudyTask')
  assert.equal(tabTitle('StudyTask', 150), '(99+) StudyTask')
  const NOW = 1_800_000_000_000
  assert.equal(notifTime(NOW / 1000 - 10, NOW), 'vừa xong')
  assert.equal(notifTime(NOW / 1000 - 7200, NOW), '2 giờ trước')
  assert.equal(notifTime(NOW / 1000 - 100000, NOW), 'hôm qua')
  assert.equal(notifTime(0, NOW), '')
})

test('thông báo điện thoại: tin nhắn khi tab ẩn đi qua service worker và mang theo cuộc trò chuyện', async () => {
  const { readFileSync } = await import('node:fs')
  const app = readFileSync(new URL('../app.js', import.meta.url), 'utf8')
  const sw = readFileSync(new URL('../public/sw.js', import.meta.url), 'utf8')
  const pwa = readFileSync(new URL('../utils/pwa.js', import.meta.url), 'utf8')
  assert.match(app, /showSystemNotification\(name \+ ' vừa nhắn tin'[^)]*intent/)   // không chỉ new Notification (Android không cho)
  assert.match(pwa, /data: \{ page, intent \}/)
  assert.match(sw, /postMessage\(\{ type: 'studytask-open', page, intent \}\)/)
  assert.match(app, /setAppBadge\?\.\(unreadNotif\)/)
})

// ── Web Push (utils/webpush.js) ──
test('Web Push: khóa VAPID base64url → byte, so khóa, thân đăng ký', async () => {
  const { urlBase64ToUint8Array, sameKey, subscriptionBody } = await import('../utils/webpush.js')
  // khóa công khai trong ví dụ RFC 8291: 65 byte, bắt đầu 0x04, có ký tự - và _ của base64url
  const k = urlBase64ToUint8Array('BP4z9KsN6nGRTbVYI_c7VJSPQTBtkgcy27mlmlMoZIIgDll6e3vCYLocInmYWAmS6TlzAC8wEqKK6PBru3jl7A8')
  assert.equal(k.length, 65); assert.equal(k[0], 4); assert.equal(k[1], 0xfe)
  assert.deepEqual([...urlBase64ToUint8Array('AQID')], [1, 2, 3])
  assert.deepEqual([...urlBase64ToUint8Array('AQI')], [1, 2])          // thiếu dấu = vẫn đọc được
  assert.equal(sameKey(k, k.buffer.slice(0)), true)
  assert.equal(sameKey(k, urlBase64ToUint8Array('AQID')), false)
  assert.equal(sameKey(null, k), false)
  const sub = { toJSON: () => ({ endpoint: 'https://fcm.googleapis.com/x', expirationTime: null, keys: { p256dh: 'a', auth: 'b', extra: 'c' } }) }
  assert.deepEqual(subscriptionBody(sub), { endpoint: 'https://fcm.googleapis.com/x', keys: { p256dh: 'a', auth: 'b' } })
  assert.equal(subscriptionBody({ endpoint: 'https://x', keys: { p256dh: 'a' } }), null)
  assert.equal(subscriptionBody(null), null)
})

test('Web Push: trạng thái nút bật thông báo đẩy (iPhone cần thêm ra màn hình chính, bị chặn, đã bật)', async () => {
  const { pushState } = await import('../utils/webpush.js')
  const on = { supported: true, permission: 'granted', subscribed: true }
  assert.equal(pushState({ supported: false, ios: true, standalone: false }).kind, 'ios-install')
  assert.match(pushState({ supported: false, ios: true, standalone: false }).text, /16\.4/)
  assert.equal(pushState({ supported: false, ios: true, standalone: true }).kind, 'unsupported')
  assert.equal(pushState({ supported: false }).canToggle, false)
  assert.equal(pushState({ ...on, serverEnabled: false }).kind, 'server-off')
  assert.equal(pushState({ supported: true, permission: 'denied' }).kind, 'blocked')
  assert.equal(pushState({ supported: true, permission: 'denied' }).canToggle, false)
  assert.deepEqual(pushState(on), { ...pushState(on), kind: 'on', on: true, canToggle: true })
  assert.equal(pushState({ supported: true, permission: 'granted', subscribed: false }).on, false)   // quyền có nhưng chưa đăng ký push
  assert.equal(pushState({ supported: true, permission: 'default', subscribed: false }).kind, 'off')
})

test('Web Push: service worker có push + notificationclick, vẫn không có fetch và không lưu đệm', async () => {
  const { readFileSync } = await import('node:fs')
  const sw = readFileSync(new URL('../public/sw.js', import.meta.url), 'utf8')
  assert.match(sw, /addEventListener\('push'/)
  assert.match(sw, /data: \{ page: d\.page \|\| 'contact', intent: d\.intent \|\| null \}/)
  assert.doesNotMatch(sw, /addEventListener\('fetch'/)
  assert.doesNotMatch(sw, /caches\./)
  const chat = readFileSync(new URL('../utils/chat.js', import.meta.url), 'utf8')
  assert.match(chat, /syncPush\(\)/)       // gắn lại đăng ký sau mỗi lần đăng nhập
})

// ── Tìm kiếm theo từ khóa ở trang Xếp lịch học & Lịch thi ──
import { matchesSchedule, scheduleSearchText } from '../utils/scheduleSearch.js'
describe('tìm theo từ khóa trong thời khóa biểu và lịch thi (scheduleSearch)', () => {
  const sub = { id: 7, name: 'Quản lý dự án Công nghệ thông tin', code: 'IT4501', namHoc: '2026-2027', ky: '1' }
  const cls = { id: 'c1', subjectId: 7, classId: 'CNTT23-08', room: 'A4.401', teacher: 'PGS.TS. Vũ Thu Oanh', format: 'offline', day: 2, description: 'Mang laptop' }
  const exam = { id: 'e1', subjectId: 7, classId: 'CNTT23-08', room: 'B2.101', teacher: 'ThS. Lê Minh', format: 'tracNghiem', date: '2026-12-21' }
  test('tìm theo tên môn không dấu, không phân biệt hoa thường, đủ mọi từ', () => {
    assert.equal(matchesSchedule(cls, sub, 'quan ly du an'), true)
    assert.equal(matchesSchedule(cls, sub, 'QUẢN LÝ'), true)
    assert.equal(matchesSchedule(cls, sub, 'quan ly giai tich'), false)
  })
  test('tìm theo mã HP, lớp, phòng, giáo viên, hình thức, học kỳ, thứ, ghi chú', () => {
    for (const q of ['it4501', 'cntt23-08', 'a4.401', 'vu thu oanh', 'truc tiep', 'hk1', '2026-2027', 'thu hai', 'laptop'])
      assert.equal(matchesSchedule(cls, sub, q), true, q)
    assert.equal(matchesSchedule(cls, sub, 'cntt23-05'), false)
    assert.equal(matchesSchedule(cls, sub, 'truc tuyen'), false)
  })
  test('lịch thi: hình thức thi, giám thị, thứ theo ngày thi', () => {
    assert.equal(matchesSchedule(exam, sub, 'trac nghiem', 'exam'), true)
    assert.equal(matchesSchedule(exam, sub, 'le minh b2.101', 'exam'), true)
    assert.equal(matchesSchedule(exam, sub, 'thu 2', 'exam'), true)          // 21/12/2026 là Thứ Hai
    assert.equal(matchesSchedule(exam, sub, 'tu luan', 'exam'), false)
  })
  test('từ khóa rỗng hoặc toàn dấu cách khớp tất cả; thiếu học phần vẫn tìm được theo lớp, phòng', () => {
    assert.equal(matchesSchedule(cls, sub, ''), true)
    assert.equal(matchesSchedule(cls, sub, '   '), true)
    assert.equal(matchesSchedule({ classId: 'CNTT26-02', room: 'A1.101' }, undefined, 'a1.101'), true)
    assert.doesNotMatch(scheduleSearchText({ classId: 'X' }, {}), /undefined|null/)
  })
})

describe('Tin tức và Thông báo: ô tìm kiếm', () => {
  const news = [
    { id: 1, title: 'Nhắc hạn nộp học phí học kỳ 1', content: 'Hạn nộp là ngày 30/12/2026.', author: 'Phòng Tài chính', date: '2026-12-01' },
    { id: 2, title: 'Lịch thi cuối kỳ', content: 'Thi từ 21/12.', author: 'Phòng Đào tạo', date: '2026-11-26', attachments: [{ url: 'u', name: 'lich-thi-HK1.pdf' }] },
    { id: 3, title: 'Khảo sát', content: '', author: 'Phòng Đào tạo', date: '2026-11-01', topic: 'khaoSat' },
  ]
  test('rỗng thì giữ nguyên; không phân biệt dấu, hoa thường; nhiều từ phải khớp đủ', () => {
    assert.equal(searchNews(news, '  '), news)
    assert.deepEqual(searchNews(news, 'HOC PHI').map(n => n.id), [1])
    assert.deepEqual(searchNews(news, 'phòng đào tạo').map(n => n.id), [2, 3])
    assert.deepEqual(searchNews(news, 'dao tao thi').map(n => n.id), [2])
  })
  test('tìm cả nội dung, tên tệp đính kèm, loại thông báo và ngày đăng', () => {
    assert.deepEqual(searchNews(news, '30/12').map(n => n.id), [1])
    assert.deepEqual(searchNews(news, 'hk1.pdf').map(n => n.id), [2])
    assert.deepEqual(searchNews(news, 'tong ket cuoi ky').map(n => n.id), [3])
    assert.deepEqual(searchNews(news, '26/11/2026').map(n => n.id), [2])
    assert.deepEqual(searchNews(news, 'khong co tin nay'), [])
  })
})

describe('bộ sắp xếp danh sách lớn (sortList)', async () => {
  const { sortRows, applySort, personSorts, givenName, SUBJECT_SORTS, GRAD_SORTS } = await import('../utils/sortList.js')
  const sv = [
    { uid: 'a', name: 'Trần Văn Bình', username: 'sv03', studentId: '2601010', className: 'K10A', cohort: '26', subjectIds: [1] },
    { uid: 'b', name: 'Nguyễn Thị An', username: 'sv01', studentId: '2601002', className: 'K9B', cohort: '25', subjectIds: [] },
    { uid: 'c', name: 'Lê Văn An', username: 'sv02', studentId: '', className: 'K10A', cohort: '26', subjectIds: [1, 2] },
    { uid: 'd', name: 'Phạm Minh Châu', username: 'sv04', studentId: '2601001', className: '', cohort: '26' },
  ]
  const opts = personSorts()
  const ids = (rows) => rows.map(r => r.uid)
  test('tên theo kiểu danh sách lớp: theo tên rồi tới họ đệm', () => {
    assert.equal(givenName('  Nguyễn Thị   An '), 'An')
    assert.deepEqual(ids(applySort(sv, opts, 'given')), ['c', 'b', 'a', 'd'])
    assert.deepEqual(ids(applySort(sv, opts, 'name')), ['c', 'b', 'd', 'a'])
  })
  test('MSSV so theo số; ô trống luôn nằm cuối dù đảo chiều', () => {
    assert.deepEqual(ids(applySort(sv, opts, 'studentId')), ['d', 'b', 'a', 'c'])
    assert.deepEqual(ids(applySort(sv, opts, 'studentId', 'desc')), ['a', 'b', 'd', 'c'])
  })
  test('lớp → MSSV: K9 trước K10, giảm dần chỉ đảo khóa chính, MSSV trong lớp vẫn tăng', () => {
    assert.deepEqual(ids(applySort(sv, opts, 'class')), ['b', 'a', 'c', 'd'])
    assert.deepEqual(ids(applySort(sv, opts, 'class', 'desc')), ['a', 'c', 'b', 'd'])
  })
  test('số học phần so theo số; khóa lạ giữ nguyên thứ tự; không đổi mảng gốc', () => {
    assert.deepEqual(ids(applySort(sv, opts, 'subjects')), ['b', 'd', 'a', 'c'])
    assert.deepEqual(ids(applySort(sv, opts, 'khong-co')), ['a', 'b', 'c', 'd'])
    assert.equal(sv[0].uid, 'a')
  })
  test('only chọn và giữ thứ tự khóa; get thay cách lấy MSSV', () => {
    const contacts = { a: { studentId: '3' }, b: { studentId: '1' } }
    const o = personSorts({ studentId: u => (contacts[u.uid] || {}).studentId }, ['studentId', 'name'])
    assert.deepEqual(o.map(x => x.key), ['studentId', 'name'])
    assert.deepEqual(ids(applySort(sv, o, 'studentId')), ['b', 'a', 'c', 'd'])
  })
  test('ổn định khi mọi khóa bằng nhau', () => {
    const rows = [{ k: 1, i: 0 }, { k: 1, i: 1 }, { k: 0, i: 2 }]
    assert.deepEqual(sortRows(rows, [r => r.k]).map(r => r.i), [2, 0, 1])
  })
  test('học phần và phiếu tốt nghiệp: chiều mặc định theo từng cách sắp', () => {
    const subs = [{ code: 'B', namHoc: '2025-2026', ky: '2' }, { code: 'A', namHoc: '2026-2027', ky: '1' }, { code: 'C', credits: 3 }]
    assert.deepEqual(applySort(subs, SUBJECT_SORTS, 'code').map(s => s.code), ['A', 'B', 'C'])
    assert.deepEqual(applySort(subs, SUBJECT_SORTS, 'term').map(s => s.code), ['A', 'B', 'C'])
    const apps = [{ id: 1, gpa: 3.1, submittedAt: '2026-11-01' }, { id: 2, gpa: '', submittedAt: '2026-12-01' }, { id: 3, gpa: '3.6', submittedAt: '2026-10-01' }]
    assert.deepEqual(applySort(apps, GRAD_SORTS, 'gpa').map(a => a.id), [3, 1, 2])
    assert.deepEqual(applySort(apps, GRAD_SORTS, 'submitted').map(a => a.id), [2, 1, 3])
  })
})

test('L38: ô chọn môn phân biệt các môn trùng tên và mã', () => {
  const a = { id: 1, name: 'Triết học Mác - Lênin', code: 'GEN101', credits: 3, namHoc: '2025-2026', ky: 1 }
  const b = { id: 2, name: 'Triết học Mác - Lênin', code: 'GEN101', credits: 3, namHoc: '2026-2027', ky: 1 }
  const c = { id: 3, name: 'Triết học Mác - Lênin', code: 'GEN101', credits: 3, namHoc: '2026-2027', ky: 1 }
  const d = { id: 4, name: 'Pháp luật đại cương', code: 'GEN103', credits: 2 }
  // không trùng: giữ như cũ
  assert.equal(subjectNote(d, [a, d]), 'GEN103 · 2 TC')
  // trùng tên và mã, khác học kỳ: thêm học kỳ
  assert.equal(subjectNote(a, [a, b]), 'GEN101 · 3 TC · HK1 · 2025-2026')
  assert.equal(subjectNote(b, [a, b]), 'GEN101 · 3 TC · HK1 · 2026-2027')
  // trùng cả học kỳ: thêm mã nội bộ, mọi dòng đều khác nhau
  const all = [a, b, c, d]
  const labels = all.map(s => subjectNote(s, all))
  assert.equal(new Set(labels).size, all.length)
  assert.equal(subjectNote(c, all), 'GEN101 · 3 TC · HK1 · 2026-2027 · #3')
})

test('L36: đọc lại dữ liệu chung: deadline mới hiện ngay, không gửi ngược, không ghi đè bản đang sửa', async () => {
  let state = { deadlines: [{ id: 1, title: 'Cũ' }], exams: [] }
  const set = (k) => (v) => { state = { ...state, [k]: v } }
  const setters = { deadlines: set('deadlines'), exams: set('exams') }
  const stored = {}
  const echo = echoGuard()
  const deps = (fresh) => ({ loadShared: async () => fresh, current: () => state, setters, echo, store: (k, v) => { stored[k] = v } })

  // giáo viên vừa thêm deadline: bản mới vào state, lưu vào máy, và useEffect lưu không gửi ngược
  const fresh = { deadlines: [{ id: 1, title: 'Cũ' }, { id: 2, title: 'Mới' }], exams: [] }
  assert.deepEqual(await refreshShared(['deadlines', 'exams'], deps(fresh)), ['deadlines'])
  assert.equal(state.deadlines.length, 2)
  assert.equal(stored.deadlines, fresh.deadlines)
  assert.equal(echo.skip('deadlines', state.deadlines), true)

  // không có gì mới: không đặt lại state (cùng nội dung, khác tham chiếu)
  const keep = state.deadlines
  assert.deepEqual(await refreshShared(['deadlines'], deps({ deadlines: [...keep] })), [])
  assert.equal(state.deadlines, keep)

  // người dùng sửa trong lúc chờ máy chủ trả lời: giữ bản đang sửa
  const edited = [{ id: 3, title: 'Đang sửa' }]
  const slow = { loadShared: async () => { state = { ...state, deadlines: edited }; return { deadlines: [] } }, current: () => state, setters, echo }
  assert.deepEqual(await refreshShared(['deadlines'], slow), [])
  assert.equal(state.deadlines, edited)

  // máy chủ trả rỗng hoặc thiếu khóa: không đổi gì
  assert.deepEqual(await refreshShared(['deadlines'], deps(null)), [])
  assert.deepEqual(await refreshShared(['exams'], deps({ deadlines: [] })), [])
  assert.equal(state.deadlines, edited)

  // đọc lỗi: ném ra cho nơi gọi, dữ liệu đang có giữ nguyên (biên bản 45)
  await assert.rejects(refreshShared(['deadlines'], { ...deps(), loadShared: async () => { throw new Error('502') } }), /502/)
  assert.equal(state.deadlines, edited)
})
