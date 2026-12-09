import type { Locale } from "./site";

export type NovemberStoryId = "thieu-nhi" | "lop-ai" | "lop-tieng-anh";

export type NovemberStory = {
  id: NovemberStoryId;
  /** Ngày diễn ra, dạng dd.mm.yyyy. */
  date: string;
  label: string;
  title: string;
  body: string;
};

/** Tin nào dùng bộ ảnh thay cho video: tên file trong /news/2011-11/{id}/, ảnh đầu là ảnh lớn. */
export const novemberGalleries: Partial<Record<NovemberStoryId, readonly string[]>> = {
  "lop-ai": ["nhom", "thay", "ban-tron", "vo-tay", "goc-coco", "banh"],
};

export type NovemberStoriesCopy = {
  stories: [NovemberStory, NovemberStory, NovemberStory];
  soundOn: string;
  soundOff: string;
};

/** Ba tin tháng 11, xếp mới nhất trước: 15/11, 12/11, 07/11. */
export const novemberStories: Record<Locale, NovemberStoriesCopy> = {
  vi: {
    stories: [
      {
        id: "thieu-nhi",
        date: "15.11.2026",
        label: "Hoạt động trải nghiệm thiếu nhi",
        title: "Chủ nhật thành thơi",
        body: "Một buổi sáng chủ nhật ở Hỷ Garden, các bạn nhỏ cùng vẽ, tô màu và làm quen với nhau. Không gian yên tĩnh để thư giãn, rộng rãi để kết nối.",
      },
      {
        id: "lop-ai",
        date: "12.11.2026",
        label: "Lớp AI Short Drama Maker",
        title: "Buổi học làm phim bằng AI",
        body: "Khoá học làm phim ngắn bằng AI trực tiếp đầu tiên tại Đà Nẵng cùng thầy Vu Lee. Mười buổi thực hành, từ ý tưởng, kịch bản, nhân vật đến video và hậu kỳ. Khoá học khép lại bằng buổi tốt nghiệp AI Film Maker, có bánh, hoa và giấy chứng nhận cho từng học viên.",
      },
      {
        id: "lop-tieng-anh",
        date: "07.11.2026",
        label: "Lớp tiếng Anh",
        title: "Học tiếng Anh cùng cô Sarah",
        body: "Các bạn nhỏ học từ vựng qua hình vẽ, bài hát và trò chơi cùng cô Sarah. Mỗi buổi học, thêm một chút tự tin để nói.",
      },
    ],
    soundOn: "Bật tiếng",
    soundOff: "Tắt tiếng",
  },
  en: {
    stories: [
      {
        id: "thieu-nhi",
        date: "15.11.2026",
        label: "Kids' experience day",
        title: "An easy Sunday",
        body: "On a Sunday morning at Hy Garden, children drew, painted and made new friends. A quiet space to relax, with plenty of room to connect.",
      },
      {
        id: "lop-ai",
        date: "12.11.2026",
        label: "AI Short Drama Maker class",
        title: "Making films with AI",
        body: "Da Nang's first in-person AI short film course with teacher Vu Lee. Ten hands-on sessions, from idea, script and characters to video and post-production. The course wrapped with an AI Film Maker graduation, with cake, flowers and a certificate for every student.",
      },
      {
        id: "lop-tieng-anh",
        date: "07.11.2026",
        label: "English class",
        title: "Learning English with Sarah",
        body: "Children learn new words through drawings, songs and games with teacher Sarah. Every class adds a little more confidence to speak.",
      },
    ],
    soundOn: "Sound on",
    soundOff: "Sound off",
  },
  zh: {
    stories: [
      {
        id: "thieu-nhi",
        date: "15.11.2026",
        label: "儿童体验活动",
        title: "悠闲的星期天",
        body: "星期天早上，孩子们在 Hỷ Garden 一起画画、涂色、结交新朋友。安静的空间适合放松，宽敞的环境方便交流。",
      },
      {
        id: "lop-ai",
        date: "12.11.2026",
        label: "AI 短剧制作课",
        title: "用 AI 拍电影",
        body: "岘港首个线下 AI 短片课程，由 Vu Lee 老师授课。十节实践课，从创意、剧本、角色到视频与后期。课程以 AI Film Maker 结业典礼收尾，蛋糕、鲜花，每位学员都获得结业证书。",
      },
      {
        id: "lop-tieng-anh",
        date: "07.11.2026",
        label: "英语课",
        title: "和 Sarah 老师学英语",
        body: "孩子们跟着 Sarah 老师，通过图画、歌曲和游戏学习新单词。每一节课，都多一点开口的自信。",
      },
    ],
    soundOn: "开启声音",
    soundOff: "关闭声音",
  },
  ko: {
    stories: [
      {
        id: "thieu-nhi",
        date: "15.11.2026",
        label: "어린이 체험 활동",
        title: "여유로운 일요일",
        body: "일요일 아침 Hỷ Garden에서 아이들이 함께 그림을 그리고 색칠하며 새 친구를 사귀었습니다. 쉬기 좋은 조용한 공간, 어울리기 좋은 넓은 공간입니다.",
      },
      {
        id: "lop-ai",
        date: "12.11.2026",
        label: "AI 숏드라마 메이커 수업",
        title: "AI로 영화 만들기",
        body: "Vu Lee 선생님과 함께하는 다낭 최초의 오프라인 AI 단편영화 과정. 아이디어, 대본, 캐릭터부터 영상과 후반 작업까지 열 번의 실습 수업입니다. 과정은 AI Film Maker 수료식으로 마무리되었고, 케이크와 꽃, 그리고 수강생 모두에게 수료증이 전달되었습니다.",
      },
      {
        id: "lop-tieng-anh",
        date: "07.11.2026",
        label: "영어 수업",
        title: "Sarah 선생님과 영어 배우기",
        body: "아이들이 Sarah 선생님과 그림, 노래, 놀이로 새 단어를 배웁니다. 수업마다 말하는 자신감이 조금씩 자랍니다.",
      },
    ],
    soundOn: "소리 켜기",
    soundOff: "소리 끄기",
  },
};
