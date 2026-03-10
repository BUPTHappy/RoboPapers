export type Lang = "en" | "zh";

type Messages = {
  nav: { home: string; archive: string; trending: string; about: string };
  home: {
    section: string;
    headline: string;
    subtitle: string;
    today: string;
    viewArchive: string;
  };
  archive: {
    title: string;
    total: string;
    exploreByTags: string;
    papers: string;
    score: string;
    published: string;
    finalVenue: string;
    preprint: string;
    backToday: string;
    visualizationPending: string;
  };
  about: {
    title: string;
    subtitle: string;
    body: string;
  };
  trending: {
    title: string;
    subtitle: string;
    body: string;
  };
  paperCard: {
    todayPaper: string;
    unknownDate: string;
    arxiv: string;
    pdf: string;
    githubRepo: string;
    projectPage: string;
    projectDemoVideo: string;
    projectDemoImage: string;
    mediaFallback: string;
    aiModel: string;
    overview: string;
    publication: string;
    aiAnalysis: string;
    title: string;
    authors: string;
    highlights: string;
    publicationDate: string;
    publicationVenue: string;
    finalPublishedIn: string;
    researchTeam: string;
    aiStructuredInterpretation: string;
    problem: string;
    keyIdea: string;
    method: string;
    experiments: string;
    limitations: string;
    whyItMatters: string;
    na: string;
  };
};

export const messages: Record<Lang, Messages> = {
  en: {
    nav: { home: "Home", archive: "Archive", trending: "Trending", about: "About" },
    home: {
      section: "Daily Editorial",
      headline: "One thoughtful Embodied AI paper, curated every day.",
      subtitle: "One impactful Embodied AI paper each day.",
      today: "Today",
      viewArchive: "View archive"
    },
    archive: {
      title: "Archive",
      total: "Total papers",
      exploreByTags: "Explore by tags",
      papers: "papers",
      score: "score",
      published: "published",
      finalVenue: "Final venue",
      preprint: "Preprint / not finalized",
      backToday: "Back to today",
      visualizationPending: "Visualization pending discovery."
    },
    about: {
      title: "About RoboPapers",
      subtitle: "Daily structured discovery for Embodied AI research.",
      body: "RoboPapers automatically discovers high-impact papers, generates AI-assisted interpretations, and archives them by research sub-domain for continuous tracking."
    },
    trending: {
      title: "Trending",
      subtitle: "Tag and topic momentum will appear here.",
      body: "This page is reserved for trend visualization (e.g., 7/30-day tag frequency, venue trends, and topic shifts)."
    },
    paperCard: {
      todayPaper: "Today's Paper",
      unknownDate: "unknown date",
      arxiv: "arXiv",
      pdf: "PDF",
      githubRepo: "GitHub Repo",
      projectPage: "Project Page",
      projectDemoVideo: "Project demo video",
      projectDemoImage: "Project demo preview",
      mediaFallback: "Visualization not found yet. Prefer video, fallback to gif/image when discovered.",
      aiModel: "AI interpretation model",
      overview: "Overview",
      publication: "Publication",
      aiAnalysis: "AI Analysis",
      title: "Title",
      authors: "Authors",
      highlights: "Highlights",
      publicationDate: "Publication Date",
      publicationVenue: "Publication Venue",
      finalPublishedIn: "Final Published In",
      researchTeam: "Research Team",
      aiStructuredInterpretation: "AI Structured Interpretation",
      problem: "Problem",
      keyIdea: "Key Idea",
      method: "Method",
      experiments: "Experiments",
      limitations: "Limitations",
      whyItMatters: "Why It Matters",
      na: "N/A"
    }
  },
  zh: {
    nav: { home: "首页", archive: "归档", trending: "趋势", about: "关于" },
    home: {
      section: "每日导读",
      headline: "每天一篇值得读的具身智能论文。",
      subtitle: "每天精选一篇有影响力的 Embodied AI 论文。",
      today: "今日",
      viewArchive: "查看归档"
    },
    archive: {
      title: "论文归档",
      total: "论文总数",
      exploreByTags: "按标签探索",
      papers: "篇",
      score: "评分",
      published: "发表",
      finalVenue: "最终发表",
      preprint: "预印本 / 尚未正式发表",
      backToday: "返回今日论文",
      visualizationPending: "可视化内容正在补充中。"
    },
    about: {
      title: "关于 RoboPapers",
      subtitle: "面向具身智能研究的每日结构化发现。",
      body: "RoboPapers 会自动发现高影响力论文，生成 AI 辅助解读，并按研究子方向归档，便于持续跟踪。"
    },
    trending: {
      title: "趋势",
      subtitle: "标签与主题趋势会展示在这里。",
      body: "此页面用于趋势可视化（例如 7/30 天标签频率、会议趋势与主题变化）。"
    },
    paperCard: {
      todayPaper: "今日论文",
      unknownDate: "日期未知",
      arxiv: "arXiv",
      pdf: "PDF",
      githubRepo: "GitHub 仓库",
      projectPage: "项目主页",
      projectDemoVideo: "项目演示视频",
      projectDemoImage: "项目演示预览",
      mediaFallback: "暂未找到可视化内容。系统会优先使用视频，其次 gif / 图片。",
      aiModel: "AI 解读模型",
      overview: "概览",
      publication: "发表信息",
      aiAnalysis: "AI 解读",
      title: "标题",
      authors: "作者",
      highlights: "亮点",
      publicationDate: "发表日期",
      publicationVenue: "发表场所",
      finalPublishedIn: "最终发表刊物",
      researchTeam: "研究团队",
      aiStructuredInterpretation: "AI 结构化解读",
      problem: "问题",
      keyIdea: "核心想法",
      method: "方法",
      experiments: "实验",
      limitations: "局限性",
      whyItMatters: "意义",
      na: "暂无"
    }
  }
};

