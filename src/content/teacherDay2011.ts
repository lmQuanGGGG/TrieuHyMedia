import type { Locale } from "./site";

export type TeacherDayChapter = {
  id: "ai-film" | "nature-artists";
  teacher: string;
  subject: string;
  title: string;
  body: string;
  quote: string;
};

export type TeacherDayCopy = {
  kicker: string;
  title: [string, string];
  lead: string;
  scroll: string;
  cards: [string, string, string];
  chapters: [TeacherDayChapter, TeacherDayChapter];
  finaleLabel: string;
  finaleTitle: string;
  finaleBody: string;
  /** Câu đối treo hai bên video tri ân (vế trái, vế phải). */
  couplet: [string, string];
  signOff: string;
  soundOn: string;
  soundOff: string;
};

export const teacherDay2011: Record<Locale, TeacherDayCopy> = {
  vi: {
    kicker: "Ngày Nhà giáo Việt Nam",
    title: ["Hai lời", "tri ân"],
    lead: "Hỷ Garden gửi lời cảm ơn đến thầy Vu Lee và cô Sarah, những người đã kiên nhẫn đứng lớp cùng chúng mình.",
    scroll: "Cuộn để xem",
    cards: ["Thầy Vu Lee · AI Film Maker", "Cô Sarah · Tiếng Anh", "20.11 · Lời cảm ơn"],
    chapters: [
      {
        id: "ai-film",
        teacher: "Thầy Vu Lee",
        subject: "Lớp AI Film Maker",
        title: "Những thước phim đầu tiên",
        body: "Lớp AI Film Maker trực tiếp đầu tiên tại Đà Nẵng đã đi qua ba buổi học. Từ cài đặt công cụ đến quy trình làm phim AI, những ý tưởng đầu tiên dần thành hình.",
        quote: "Tương lai được tạo nên từ những lựa chọn của ngày hôm nay.",
      },
      {
        id: "nature-artists",
        teacher: "Cô Sarah",
        subject: "Lớp tiếng Anh",
        title: "Finding our voice",
        body: "Một chiều chủ nhật ở Hỷ Garden, các bạn nhỏ học tiếng Anh qua màu sắc của thiên nhiên. Mỗi lời nói, thêm một chút tự tin.",
        quote: "Ai cũng từng là một đứa trẻ tò mò với cả thế giới.",
      },
    ],
    finaleLabel: "20.11.2026",
    finaleTitle: "Lời cảm ơn nên nói từ lâu",
    couplet: ["Mười năm trồng cây", "Trăm năm trồng người"],
    finaleBody: "Có những lời thầy cô dặn, lúc còn đi học chỉ nghe qua. Nhiều năm sau mới nhớ đúng lời dặn ấy. Hỷ xin gửi lời cảm ơn chân thành đến thầy Vu Lee, cô Sarah và những thầy cô ngoài kia.",
    signOff: "Trân trọng,",
    soundOn: "Bật tiếng",
    soundOff: "Tắt tiếng",
  },
  en: {
    kicker: "Vietnamese Teachers' Day",
    title: ["Two notes", "of thanks"],
    lead: "Hy Garden thanks teacher Vu Lee and teacher Sarah for every patient hour they spent in class with us.",
    scroll: "Scroll to view",
    cards: ["Vu Lee · AI Film Maker", "Sarah · English", "20.11 · Thank you"],
    chapters: [
      {
        id: "ai-film",
        teacher: "Teacher Vu Lee",
        subject: "AI Film Maker class",
        title: "Our first frames",
        body: "Da Nang's first in-person AI Film Maker class has now completed three sessions. From setting up the tools to the AI production workflow, first ideas slowly took shape.",
        quote: "The future is built from the choices we make today.",
      },
      {
        id: "nature-artists",
        teacher: "Teacher Sarah",
        subject: "English class",
        title: "Finding our voice",
        body: "One Sunday afternoon at Hy Garden, young learners explored English through the colours of nature. Every word, a little more confidence.",
        quote: "We were all once children curious about the whole world.",
      },
    ],
    finaleLabel: "20.11.2026",
    finaleTitle: "A thank-you long overdue",
    couplet: ["Ten years to grow trees", "A hundred to grow people"],
    finaleBody: "Some advice from our teachers we only half heard at school. Years later, we remember it exactly. Hy Garden sincerely thanks Vu Lee, Sarah and every teacher out there.",
    signOff: "With gratitude,",
    soundOn: "Sound on",
    soundOff: "Sound off",
  },
  zh: {
    kicker: "越南教师节",
    title: ["两份", "感谢"],
    lead: "Hỷ Garden 感谢 Vu Lee 老师和 Sarah 老师，感谢你们耐心地陪伴我们上课。",
    scroll: "向下滚动",
    cards: ["Vu Lee 老师 · AI 电影", "Sarah 老师 · 英语", "20.11 · 感谢"],
    chapters: [
      {
        id: "ai-film",
        teacher: "Vu Lee 老师",
        subject: "AI Film Maker 课程",
        title: "最初的影像",
        body: "岘港首个线下 AI Film Maker 课程已完成三节课。从安装工具到 AI 影片制作流程，最初的创意渐渐成形。",
        quote: "未来由今天的选择造就。",
      },
      {
        id: "nature-artists",
        teacher: "Sarah 老师",
        subject: "英语课",
        title: "Finding our voice",
        body: "一个周日下午，孩子们在 Hỷ Garden 通过大自然的色彩学习英语。每说一句，就多一分自信。",
        quote: "每个人都曾是对世界充满好奇的孩子。",
      },
    ],
    finaleLabel: "20.11.2026",
    finaleTitle: "早该说出口的感谢",
    couplet: ["十年树木", "百年树人"],
    finaleBody: "有些老师的叮嘱，上学时只是听过。多年后才真正记起。Hỷ 衷心感谢 Vu Lee 老师、Sarah 老师以及所有的老师们。",
    signOff: "谨致谢意，",
    soundOn: "打开声音",
    soundOff: "关闭声音",
  },
  ko: {
    kicker: "베트남 스승의 날",
    title: ["두 개의", "감사 인사"],
    lead: "Hỷ Garden이 Vu Lee 선생님과 Sarah 선생님께 함께해 주신 모든 수업에 감사드립니다.",
    scroll: "스크롤하여 보기",
    cards: ["Vu Lee · AI 영화", "Sarah · 영어", "20.11 · 감사"],
    chapters: [
      {
        id: "ai-film",
        teacher: "Vu Lee 선생님",
        subject: "AI Film Maker 수업",
        title: "첫 번째 장면들",
        body: "다낭 최초의 오프라인 AI Film Maker 수업이 세 번의 수업을 마쳤습니다. 도구 설치부터 AI 영화 제작 과정까지, 첫 아이디어가 조금씩 모양을 갖췄습니다.",
        quote: "미래는 오늘의 선택으로 만들어집니다.",
      },
      {
        id: "nature-artists",
        teacher: "Sarah 선생님",
        subject: "영어 수업",
        title: "Finding our voice",
        body: "어느 일요일 오후, 아이들은 Hỷ Garden에서 자연의 색으로 영어를 배웠습니다. 한 마디마다 자신감이 조금씩 자랐습니다.",
        quote: "누구나 한때는 세상이 궁금한 아이였습니다.",
      },
    ],
    finaleLabel: "20.11.2026",
    finaleTitle: "오래전에 했어야 할 감사",
    couplet: ["십년수목", "백년수인"],
    finaleBody: "학교 다닐 때 흘려들었던 선생님의 말씀을 몇 년이 지나서야 정확히 기억합니다. Hỷ는 Vu Lee 선생님, Sarah 선생님 그리고 모든 선생님께 진심으로 감사드립니다.",
    signOff: "감사의 마음을 담아,",
    soundOn: "소리 켜기",
    soundOff: "소리 끄기",
  },
};
