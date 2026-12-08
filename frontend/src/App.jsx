import { useEffect, useRef, useState } from 'react';

const apiBase = import.meta.env.VITE_API_BASE_URL || '/api';

const networkNodes = [
  { name: 'Cases', left: '14%', top: '18%', pageIndex: 2 },
  { name: 'Laws', left: '28%', top: '62%', pageIndex: 1 },
  { name: 'Precedents', left: '70%', top: '22%', pageIndex: 2 },
  { name: 'Courts', left: '78%', top: '66%', pageIndex: 3 },
  { name: 'Judges', left: '52%', top: '78%', pageIndex: 3 },
  { name: 'Issues', left: '18%', top: '72%', pageIndex: 1 },
];

const coreCategories = [
  { label: 'Case DNA', pageIndex: 1 },
  { label: 'Precedents', pageIndex: 2 },
  { label: 'Reasoning', pageIndex: 3 },
  { label: 'Timeline', pageIndex: 3 },
];

const claritySteps = [
  '100+ pages',
  'Thousands of words',
  'Dozens of citations',
  'Hours of research',
];

const dnaNodes = ['Facts', 'Issues', 'Laws', 'Arguments', 'Precedents', 'Reasoning', 'Decision'];

const dnaNodeDetails = {
  'CURRENT CASE': {
    title: 'Current demo case',
    detail: 'State of Karnataka v. Rakesh Rao is the fictional sample case bundled with LegalLens AI. This overview is for demonstrating the Case DNA view.',
  },
  Facts: {
    title: 'Key facts',
    detail: 'The sample describes a detention order and prolonged incarceration, with a claim that review of the detention was not timely.',
  },
  Issues: {
    title: 'Legal issues',
    detail: 'The central issue in the sample is whether continued detention without timely review and reasoned consideration is consistent with personal liberty.',
  },
  Laws: {
    title: 'Laws and provisions',
    detail: 'The sample discusses Article 21 of the Constitution of India and procedural safeguards. Verify applicable law against authoritative sources.',
  },
  Arguments: {
    title: 'Party arguments',
    detail: 'The petitioner challenges the detention on liberty and procedural fairness grounds. The State’s position is described generally as balancing state power with due process.',
  },
  Precedents: {
    title: 'Related precedents',
    detail: 'The demo precedent library includes Hussainara Khatoon, Maneka Gandhi, A.K. Gopalan, and K.S. Puttaswamy. These are topic matches, not a complete precedent search.',
  },
  Reasoning: {
    title: 'Court reasoning',
    detail: 'The sample emphasizes timely review, fair procedure, and reasoned legal consideration as safeguards against arbitrary deprivation of liberty.',
  },
  Decision: {
    title: 'Decision',
    detail: 'In the fictional sample, the court states that arbitrary deprivation of liberty without a reasoned legal process is inconsistent with constitutional guarantees.',
  },
};

const precedentData = [
  { name: 'Hussainara Khatoon v. State of Bihar', court: 'Supreme Court · 1979', relevance: 92, reason: 'Similar legal issue + similar fact pattern', tag: 'Article 21' },
  { name: 'Maneka Gandhi v. Union of India', court: 'Supreme Court · 1978', relevance: 88, reason: 'Procedural fairness and liberty framework', tag: 'Due process' },
  { name: 'K.S. Puttaswamy v. Union of India', court: 'Supreme Court · 2017', relevance: 84, reason: 'Privacy and liberty protections', tag: 'Personal liberty' },
];

const radarCaseData = [
  { label: 'Case A', ...precedentData[0] },
  { label: 'Case B', ...precedentData[1] },
  { label: 'Case C', ...precedentData[2] },
  {
    label: 'Case D',
    name: 'A.K. Gopalan v. State of Madras',
    court: 'Supreme Court · 1950',
    tag: 'Personal liberty',
    reason: 'A foundational decision on personal liberty referenced in the demo precedent library.',
  },
];

function getCaseSearchUrl(caseName, court) {
  return `https://indiankanoon.org/search/?formInput=${encodeURIComponent(`${caseName} ${court}`)}`;
}

const reasoningFlow = [
  { label: 'Fact', key: 'facts' },
  { label: 'Issue', key: 'issues' },
  { label: 'Law', key: 'laws' },
  { label: 'Precedent', key: 'precedents' },
  { label: 'Reasoning', key: 'reasoning' },
  { label: 'Conclusion', key: 'conclusion' },
];

const demoReasoningSteps = {
  facts: [
    'The fictional sample describes a detention order and prolonged incarceration, with a claim that review was not timely.',
  ],
  issues: [
    'The sample asks whether continued detention without timely review is consistent with personal liberty and procedural fairness.',
  ],
  laws: [
    'The sample refers to Article 21 of the Constitution of India and procedural safeguards.',
  ],
  precedents: [
    'The bundled demo library includes Hussainara Khatoon, Maneka Gandhi, A.K. Gopalan, and K.S. Puttaswamy as topic matches.',
  ],
  reasoning: [
    'The sample reasoning emphasizes timely review, fair procedure, and reasoned consideration as safeguards against arbitrary deprivation of liberty.',
  ],
  conclusion: [
    'In the fictional sample, the court states that deprivation of liberty without a reasoned legal process is inconsistent with constitutional guarantees.',
  ],
};

const stats = [
  { label: 'Documents analyzed', value: '128' },
  { label: 'Cases found', value: '1,480' },
  { label: 'Research sessions', value: '84' },
  { label: 'Saved cases', value: '37' },
];

const appPages = [
  { title: 'Overview', shortTitle: 'Overview', hint: 'Your legal intelligence workspace' },
  { title: 'Case DNA', shortTitle: 'Case DNA', hint: 'Explore the structure of a case' },
  { title: 'Precedents', shortTitle: 'Precedents', hint: 'Find related judgments' },
  { title: 'Analysis', shortTitle: 'Analysis', hint: 'Trace judicial reasoning and conflicts' },
  { title: 'Research', shortTitle: 'Research', hint: 'Ask a question and inspect sources' },
];

function getApiErrorMessage(detail, fallback) {
  if (typeof detail === 'string') return detail;
  if (Array.isArray(detail)) {
    return detail.map((issue) => {
      const location = issue.loc?.slice(1).join('.');
      return `${location ? `${location}: ` : ''}${issue.msg || 'Invalid request.'}`;
    }).join(' ');
  }
  return fallback;
}

function getAssistantGuidance(question) {
  const text = question.toLowerCase();
  if (/upload|analy[sz]e|document|pdf|docx|file/.test(text)) {
    return {
      text: 'To analyze a document, choose “Analyze a Case” on the Overview page. Sign in or create an account, then upload a PDF, DOCX, TXT, PNG, or JPG file up to 20 MB. You can also download a sample from that dialog.',
      action: 'Open document analysis',
      modal: 'upload',
    };
  }
  if (/precedent|similar case|judgment|case law|related case/.test(text)) {
    return { text: 'The Precedents page lists related judgments from the bundled demo library. Open a case to review its details and source link. These are topic matches, so verify them against the original record.', action: 'Go to Precedents', page: 2 };
  }
  if (/dna|fact|issue|party|law|provision|structure/.test(text)) {
    return { text: 'Case DNA organizes a case into facts, issues, laws, arguments, precedents, reasoning, and decision. Choose a node to see its details. The bundled case is fictional demo content.', action: 'Open Case DNA', page: 1 };
  }
  if (/reason|analysis|timeline|compare|conflict/.test(text)) {
    return { text: 'The Analysis page helps trace reasoning, compare judgments, view dated events, read plain-language definitions for detected terms, and check items against the source. Upload a judgment to populate these tools.', action: 'Go to Analysis', page: 3 };
  }
  if (/glossary|legal term|definition|checklist|review list|ask.*(uploaded|this case|document)|question.*(uploaded|this case|document)/.test(text)) {
    return { text: 'After uploading a judgment, open Analysis to ask questions grounded in that document, review the dated-event timeline, see definitions for selected legal terms, and work through the source-review checklist.', action: 'Go to Analysis', page: 3 };
  }
  if (/research|search|ask|question|source|citation|legal help|law/.test(text)) {
    return { text: 'Research lets you ask a legal question, inspect matching case candidates, and review source passages. Enter your question on the Research page. Treat results as research leads and verify them with authoritative sources; this tool does not give legal advice.', action: 'Open Research', page: 4 };
  }
  if (/where|start|overview|home|navigate|find|feature|what can|help|confus|difficult/.test(text)) {
    return { text: 'Of course. Here’s a quick guide: Overview is your starting point; Case DNA breaks a case into its parts; Precedents shows related judgments; Analysis includes document questions, a timeline, glossary, review checklist, reasoning, and comparisons; Research searches legal questions and source passages. To analyze your own document, choose “Analyze a Case” and sign in.', action: 'Show me Research', page: 4 };
  }
  return { text: 'I can guide you around LegalLens: ask where to upload a document, what Case DNA means, how to find precedents, how Analysis works, or how to use Research. For a legal question, I can take you to Research, where you can inspect source passages.', action: 'Open Research', page: 4 };
}

function App() {
  const [activePage, setActivePage] = useState(0);
  const [searchQuery, setSearchQuery] = useState('procedural fairness and liberty');
  const [submittedQuery, setSubmittedQuery] = useState('procedural fairness and liberty');
  const [searchVersion, setSearchVersion] = useState(0);
  const [precedents, setPrecedents] = useState([]);
  const [searchError, setSearchError] = useState('');
  const [ragError, setRagError] = useState('');
  const [isSearching, setIsSearching] = useState(false);
  const [ragAnswer, setRagAnswer] = useState('Searching indexed sources...');
  const [ragCitations, setRagCitations] = useState([]);
  const [activeModal, setActiveModal] = useState('');
  const [assistantOpen, setAssistantOpen] = useState(false);
  const [assistantInput, setAssistantInput] = useState('');
  const [assistantMessages, setAssistantMessages] = useState([
    { id: 'welcome', role: 'assistant', text: 'Hi, I’m your LegalLens guide. Tell me what you’re trying to do, or ask what any section is for.' },
  ]);
  const [selectedCase, setSelectedCase] = useState(null);
  const [selectedDnaNode, setSelectedDnaNode] = useState(null);
  const [selectedReasoningStep, setSelectedReasoningStep] = useState(null);
  const [stressTestSide, setStressTestSide] = useState('petitioner');
  const [documentAnalysis, setDocumentAnalysis] = useState(null);
  const [caseQuestion, setCaseQuestion] = useState('');
  const [caseQuestionAnswer, setCaseQuestionAnswer] = useState(null);
  const [caseQuestionError, setCaseQuestionError] = useState('');
  const [isAskingCaseQuestion, setIsAskingCaseQuestion] = useState(false);
  const [checkedReviewItems, setCheckedReviewItems] = useState([]);
  const [authMode, setAuthMode] = useState('login');
  const [authForm, setAuthForm] = useState({ email: '', full_name: '', password: '' });
  const [authError, setAuthError] = useState('');
  const [authMessage, setAuthMessage] = useState('');
  const [isAuthenticating, setIsAuthenticating] = useState(false);
  const [accessToken, setAccessToken] = useState(() => sessionStorage.getItem('legallens_access_token') || '');
  const [returnToUpload, setReturnToUpload] = useState(false);
  const [selectedFile, setSelectedFile] = useState(null);
  const [uploadError, setUploadError] = useState('');
  const [uploadResult, setUploadResult] = useState(null);
  const [isUploading, setIsUploading] = useState(false);
  const [downloadingBrief, setDownloadingBrief] = useState('');
  const [briefDownloadError, setBriefDownloadError] = useState('');
  const [userDocuments, setUserDocuments] = useState([]);
  const [comparisonSamples, setComparisonSamples] = useState([]);
  const [compareIds, setCompareIds] = useState([
    'sample:bail_arnesh_kumar_2014.txt',
    'sample:privacy_puttaswamy_2017.txt',
  ]);
  const [documentComparison, setDocumentComparison] = useState(null);
  const [compareError, setCompareError] = useState('');
  const [isComparing, setIsComparing] = useState(false);
  const [savedResearch, setSavedResearch] = useState(() => {
    try { return JSON.parse(localStorage.getItem('legallens_saved_research') || '[]'); }
    catch { return []; }
  });
  const searchInputRef = useRef(null);
  const assistantMessagesRef = useRef(null);

  useEffect(() => {
    if (assistantOpen) assistantMessagesRef.current?.scrollTo({ top: assistantMessagesRef.current.scrollHeight, behavior: 'smooth' });
  }, [assistantMessages, assistantOpen]);

  useEffect(() => {
    localStorage.setItem('legallens_saved_research', JSON.stringify(savedResearch));
  }, [savedResearch]);

  useEffect(() => {
    fetch(`${apiBase}/compare/samples`)
      .then((response) => response.ok ? response.json() : [])
      .then(setComparisonSamples)
      .catch(() => setComparisonSamples([]));
  }, []);

  useEffect(() => {
    if (!accessToken) { setUserDocuments([]); return; }
    let active = true;
    fetch(`${apiBase}/documents`, { headers: { Authorization: `Bearer ${accessToken}` } })
      .then((response) => response.ok ? response.json() : [])
      .then((documents) => { if (active) setUserDocuments(documents); })
      .catch(() => { if (active) setUserDocuments([]); });
    return () => { active = false; };
  }, [accessToken]);

  useEffect(() => {
    if (!submittedQuery) return undefined;

    const controller = new AbortController();
    let isCurrent = true;

    const fetchResearch = async () => {
      setIsSearching(true);
      setSearchError('');
      setRagError('');
      setPrecedents([]);
      setRagCitations([]);
      setRagAnswer('Searching indexed sources...');

      const searchRequest = fetch(
        `${apiBase}/search?q=${encodeURIComponent(submittedQuery)}&court=Supreme%20Court%20of%20India`,
        { signal: controller.signal },
      ).then(async (response) => {
        if (!response.ok) throw new Error(`Case search failed (HTTP ${response.status}).`);
        return response.json();
      });

      const ragRequest = fetch(`${apiBase}/rag`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', ...(accessToken ? { Authorization: `Bearer ${accessToken}` } : {}) },
        body: JSON.stringify({ question: submittedQuery, top_k: 2 }),
        signal: controller.signal,
      }).then(async (response) => {
        if (!response.ok) throw new Error(`Grounded answer failed (HTTP ${response.status}).`);
        return response.json();
      });

      const [searchResult, ragResult] = await Promise.allSettled([searchRequest, ragRequest]);
      if (!isCurrent) return;

      if (searchResult.status === 'fulfilled') {
        setPrecedents((searchResult.value.results || []).map((item) => ({
          name: item.case_name,
          year: item.year,
          score: `${item.matched_topics?.length || 0} topic matches`,
          reason: item.why,
        })));
      } else if (searchResult.reason?.name !== 'AbortError') {
        setSearchError(searchResult.reason?.message || 'Case search is temporarily unavailable.');
      }

      if (ragResult.status === 'fulfilled') {
        setRagAnswer(ragResult.value.answer || 'No answer is available for this question.');
        setRagCitations(ragResult.value.citations || []);
      } else if (ragResult.reason?.name !== 'AbortError') {
        setRagAnswer('');
        setRagError(ragResult.reason?.message || 'Grounded answer service is temporarily unavailable.');
      }

      setIsSearching(false);
    };

    fetchResearch();
    return () => {
      isCurrent = false;
      controller.abort();
    };
  }, [submittedQuery, searchVersion, accessToken]);

  useEffect(() => {
    if (!activeModal) return undefined;
    const handleEscape = (event) => {
      if (event.key === 'Escape') setActiveModal('');
    };
    window.addEventListener('keydown', handleEscape);
    return () => window.removeEventListener('keydown', handleEscape);
  }, [activeModal]);

  const navigateToPage = (pageIndex) => {
    setActivePage(Math.max(0, Math.min(appPages.length - 1, pageIndex)));
    window.scrollTo({ top: 0, behavior: 'auto' });
  };

  const focusResearch = () => {
    navigateToPage(4);
    window.setTimeout(() => searchInputRef.current?.focus(), 350);
  };

  const submitAssistantQuestion = (question = assistantInput) => {
    const prompt = question.trim();
    if (!prompt) return;
    const answer = getAssistantGuidance(prompt);
    setAssistantMessages((messages) => [
      ...messages,
      { id: `${Date.now()}-user`, role: 'user', text: prompt },
      { id: `${Date.now()}-assistant`, role: 'assistant', text: answer.text, action: answer.action, page: answer.page, modal: answer.modal },
    ]);
    setAssistantInput('');
  };

  const followAssistantAction = (message) => {
    if (message.modal) setActiveModal(message.modal);
    if (Number.isInteger(message.page)) navigateToPage(message.page);
    setAssistantOpen(false);
  };

  const openAuth = (mode = 'login', resumeUpload = false) => {
    setAuthMode(mode);
    setAuthError('');
    setAuthMessage('');
    setReturnToUpload(resumeUpload);
    setActiveModal('auth');
  };

  const handleSearch = (event) => {
    event.preventDefault();
    const query = searchQuery.trim();
    if (!query) {
      setSearchError('Enter a legal issue or question to search.');
      return;
    }
    setSubmittedQuery(query);
    setSearchVersion((version) => version + 1);
  };

  const saveCurrentResearch = () => {
    if (!submittedQuery || savedResearch.some((item) => item.query === submittedQuery)) return;
    setSavedResearch((items) => [{
      id: `${Date.now()}-${Math.random().toString(36).slice(2)}`,
      query: submittedQuery,
      answer: ragAnswer,
      citations: ragCitations,
      precedents,
      savedAt: new Date().toISOString(),
    }, ...items]);
  };

  const handleAuthSubmit = async (event) => {
    event.preventDefault();
    setAuthError('');
    setAuthMessage('');
    setIsAuthenticating(true);

    try {
      const payload = authMode === 'register'
        ? authForm
        : { email: authForm.email, password: authForm.password };
      const response = await fetch(`${apiBase}/auth/${authMode}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      const data = await response.json();
      if (!response.ok) {
        throw new Error(getApiErrorMessage(data.detail, `Request failed (HTTP ${response.status}).`));
      }

      if (authMode === 'register') {
        setAuthMode('login');
        setAuthMessage('Account created. Sign in with your new credentials.');
        return;
      }

      sessionStorage.setItem('legallens_access_token', data.access_token);
      setAccessToken(data.access_token);
      setAuthMessage('You are signed in.');
      if (returnToUpload) {
        setActiveModal('upload');
        setReturnToUpload(false);
      }
    } catch (error) {
      setAuthError(error.message || 'Unable to complete authentication.');
    } finally {
      setIsAuthenticating(false);
    }
  };

  const handleUpload = async (event) => {
    event.preventDefault();
    setUploadError('');
    setUploadResult(null);

    if (!selectedFile) {
      setUploadError('Choose a PDF, DOCX, TXT, PNG, or JPG file to continue.');
      return;
    }

    const allowedExtensions = /\.(pdf|docx|txt|png|jpe?g)$/i;
    if (!allowedExtensions.test(selectedFile.name)) {
      setUploadError('This file type is not supported. Choose a PDF, DOCX, TXT, PNG, or JPG file.');
      return;
    }
    if (selectedFile.size > 20 * 1024 * 1024) {
      setUploadError('The file is larger than the 20 MB limit.');
      return;
    }

    setIsUploading(true);
    try {
      const formData = new FormData();
      formData.append('file', selectedFile);
      const response = await fetch(`${apiBase}/documents/upload`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${accessToken}` },
        body: formData,
      });
      const data = await response.json();
      if (!response.ok) {
        const error = new Error(getApiErrorMessage(data.detail, `Upload failed (HTTP ${response.status}).`));
        error.status = response.status;
        throw error;
      }
      setDocumentAnalysis(data.analysis ? {
        fileName: selectedFile.name,
        documentId: data.document_id,
        steps: data.analysis,
        timeline: data.timeline || [],
        glossary: data.glossary || [],
        reviewChecklist: data.review_checklist || [],
      } : null);
      setCaseQuestionAnswer(null);
      setCaseQuestionError('');
      setCaseQuestion('');
      setCheckedReviewItems([]);
      setUploadResult(data);
      setUserDocuments((documents) => documents.some((document) => document.id === data.document_id)
        ? documents
        : [{ id: data.document_id, file_name: selectedFile.name, status: data.status }, ...documents]);
    } catch (error) {
      if (error.status === 401 || error.message === 'Could not validate credentials') {
        sessionStorage.removeItem('legallens_access_token');
        setAccessToken('');
        setAuthMode('login');
        setAuthError('');
        setAuthMessage('Your session expired. Sign in again to continue; your selected document is still ready.');
        setReturnToUpload(true);
        setActiveModal('auth');
      } else {
        setUploadError(error.message || 'Unable to upload this document.');
      }
    } finally {
      setIsUploading(false);
    }
  };

  const handleLogout = () => {
    sessionStorage.removeItem('legallens_access_token');
    setAccessToken('');
    setAuthMessage('You have been signed out.');
  };

  const askUploadedCase = async (event) => {
    event.preventDefault();
    if (!documentAnalysis?.documentId || !caseQuestion.trim()) return;
    setCaseQuestionError('');
    setCaseQuestionAnswer(null);
    setIsAskingCaseQuestion(true);
    try {
      const response = await fetch(`${apiBase}/rag`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${accessToken}` },
        body: JSON.stringify({ question: caseQuestion.trim(), document_id: documentAnalysis.documentId, top_k: 3 }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(getApiErrorMessage(data.detail, `Question failed (HTTP ${response.status}).`));
      setCaseQuestionAnswer(data);
    } catch (error) {
      setCaseQuestionError(error.message || 'Could not search this document.');
    } finally {
      setIsAskingCaseQuestion(false);
    }
  };

  const downloadCaseBrief = async (format) => {
    if (!uploadResult?.document_id || downloadingBrief) return;
    setBriefDownloadError('');
    setDownloadingBrief(format);
    try {
      const response = await fetch(`${apiBase}/documents/${encodeURIComponent(uploadResult.document_id)}/brief?format=${format}`, {
        headers: { Authorization: `Bearer ${accessToken}` },
      });
      if (!response.ok) {
        const data = await response.json().catch(() => ({}));
        throw new Error(getApiErrorMessage(data.detail, `Brief download failed (HTTP ${response.status}).`));
      }
      const blob = await response.blob();
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      const disposition = response.headers.get('Content-Disposition') || '';
      const fileName = disposition.match(/filename="?([^";]+)"?/i)?.[1];
      link.href = url;
      link.download = fileName || `${(selectedFile?.name || 'case').replace(/\.[^.]+$/, '')}-case-review-brief.${format}`;
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.setTimeout(() => URL.revokeObjectURL(url), 1000);
    } catch (error) {
      setBriefDownloadError(error.message || 'Unable to prepare the case brief.');
    } finally {
      setDownloadingBrief('');
    }
  };

  const compareDocuments = async () => {
    setCompareError('');
    setDocumentComparison(null);
    if (!compareIds[0] || !compareIds[1] || compareIds[0] === compareIds[1]) {
      setCompareError('Select two different uploaded documents.');
      return;
    }
    setIsComparing(true);
    try {
      const response = await fetch(`${apiBase}/compare`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${accessToken}` },
        body: JSON.stringify({ document_id_a: compareIds[0], document_id_b: compareIds[1] }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(getApiErrorMessage(data.detail, 'Comparison failed.'));
      setDocumentComparison(data);
    } catch (error) {
      setCompareError(error.message || 'Unable to compare these documents.');
    } finally { setIsComparing(false); }
  };

  const deleteUserDocument = async (documentId) => {
    const response = await fetch(`${apiBase}/documents/${documentId}`, {
      method: 'DELETE', headers: { Authorization: `Bearer ${accessToken}` },
    });
    if (!response.ok) {
      const data = await response.json().catch(() => ({}));
      setCompareError(getApiErrorMessage(data.detail, 'Could not delete this document.'));
      return;
    }
    setUserDocuments((documents) => documents.filter((document) => document.id !== documentId));
    setCompareIds((ids) => ids.map((id) => id === documentId ? '' : id));
    setDocumentComparison(null);
  };

  const selectedReasoningData = reasoningFlow.find((step) => step.label === selectedReasoningStep);

  return (
    <div className="legal-page-shell">
      <header className="top-nav">
        <div className="brand-wrap">
          <div className="brand-mark">L</div>
          <div>
            <div className="brand-name">LegalLens AI</div>
            <div className="brand-subtitle">From legal complexity to clear intelligence.</div>
          </div>
        </div>

        <nav className="top-nav-links" aria-label="Workspace pages">
          {appPages.map((page, index) => (
            <button
              key={page.shortTitle}
              className={`nav-link ${activePage === index ? 'active' : ''}`}
              aria-current={activePage === index ? 'page' : undefined}
              onClick={() => navigateToPage(index)}
            >
              {page.shortTitle}
            </button>
          ))}
        </nav>

        <div className="nav-actions">
          {accessToken ? (
            <button className="ghost-btn" onClick={handleLogout}>Log out</button>
          ) : (
            <button className="ghost-btn" onClick={() => openAuth()}>Log in</button>
          )}
          <button className="primary-btn" onClick={() => setActiveModal('pricing')}>Pricing</button>
        </div>
      </header>

      <main className="page-content">
        <section className="page-heading" aria-live="polite">
          <div>
            <p className="eyebrow">LEGAL INTELLIGENCE WORKSPACE</p>
            <h1>{appPages[activePage].title}</h1>
            <p>{appPages[activePage].hint}</p>
          </div>
          <span className="page-count">PAGE {activePage + 1} OF {appPages.length}</span>
        </section>

        <nav className="page-step-nav" aria-label="Choose a workspace page">
          {appPages.map((page, index) => (
            <button
              key={page.shortTitle}
              className={`page-step ${activePage === index ? 'active' : ''} ${activePage > index ? 'visited' : ''}`}
              aria-current={activePage === index ? 'step' : undefined}
              onClick={() => navigateToPage(index)}
            >
              <span>{String(index + 1).padStart(2, '0')}</span>
              {page.shortTitle}
            </button>
          ))}
        </nav>

        {activePage === 0 && (
          <>
        <section className="hero-section" id="platform">
          <div className="hero-copy">
            <p className="eyebrow">LEGAL INTELLIGENCE REIMAGINED</p>
            <h2>
              Understand the case.<br />
              Discover the precedent.<br />
              See the connection.
            </h2>
            <p className="hero-description">
              AI-powered legal research intelligence built for modern legal professionals.
            </p>
            <div className="hero-actions">
              <button className="primary-btn large" onClick={focusResearch}>Explore Legal Intelligence</button>
              <button className="ghost-btn large" onClick={() => setActiveModal('demo')}>View Demo</button>
            </div>
          </div>

          <div className="hero-visual">
            <div className="orbit-surface" />
            <div className="legal-core">
              <span className="inner-label">LEGAL INTELLIGENCE CORE</span>
              <button className="core-analyze" onClick={() => setActiveModal('upload')}>Analyze a Case</button>
              <div className="core-categories" aria-label="Explore legal intelligence">
                {coreCategories.map((category) => (
                  <button
                    key={category.label}
                    type="button"
                    onClick={() => navigateToPage(category.pageIndex)}
                  >
                    {category.label}
                  </button>
                ))}
              </div>
            </div>

            {networkNodes.map((node) => (
              <button
                key={node.name}
                type="button"
                className="floating-node"
                style={{ left: node.left, top: node.top }}
                aria-label={`Explore ${node.name}`}
                onClick={() => navigateToPage(node.pageIndex)}
              >
                {node.name}
              </button>
            ))}
          </div>
        </section>

        <section className="stats-grid">
          {stats.map((stat) => (
            <article key={stat.label} className="stat-card">
              <div className="stat-value">{stat.value}</div>
              <div className="stat-label">{stat.label}</div>
            </article>
          ))}
        </section>

        <section className="story-section">
          <div className="section-heading">
            <p className="eyebrow">THE PROBLEM</p>
            <h2>From chaos to clarity.</h2>
          </div>

          <div className="chaos-visual">
            <div className="document-stack">
              <div className="document-panel large">
                <span className="document-title">DEMO JUDGMENT</span>
                <h3 className="document-case-title">State of Karnataka v. Rakesh Rao</h3>
                <p className="document-meta">Illustrative sample · Personal liberty</p>
                <p className="document-excerpt">
                  “The applicant challenges continued detention without timely review, raising questions
                  about personal liberty and procedural fairness.”
                </p>
                <div className="document-summary">
                  <strong>Key point</strong>
                  <span>Review the facts, safeguards, and cited authority together.</span>
                </div>
                <p className="document-disclaimer">
                  Fictional demo content. Verify facts and law against original sources.
                </p>
              </div>
            </div>

            <div className="transformation-flow">
              {claritySteps.map((step, index) => (
                <div key={step} className="flow-step">
                  <span className="step-index">0{index + 1}</span>
                  <span>{step}</span>
                </div>
              ))}
            </div>

            <div className="signals-panel">
              <h3>Legal Intelligence</h3>
              <ul>
                <li>Facts extracted</li>
                <li>Issues identified</li>
                <li>Laws mapped</li>
                <li>Precedents ranked</li>
                <li>Reasoning clarified</li>
              </ul>
            </div>
          </div>
        </section>
          </>
        )}

        {activePage === 1 && (
        <section className="section-block case-dna-block" id="knowledge-graph">
          <div className="section-heading split-heading">
            <div>
              <p className="eyebrow">CASE DNA</p>
              <h2>Understand the legal anatomy of a case.</h2>
            </div>
            <span className="small-badge">Interactive structure</span>
          </div>

          <div className="dna-map">
            <button
              type="button"
              className="dna-node central"
              onClick={() => {
                setSelectedDnaNode('CURRENT CASE');
                setActiveModal('dna');
              }}
            >
              CURRENT CASE
            </button>
            {dnaNodes.map((label, index) => {
              const angles = [0, 45, 90, 135, 180, 225, 270];
              const angle = (angles[index] * Math.PI) / 180;
              const radius = 180;
              const x = Math.cos(angle) * radius;
              const y = Math.sin(angle) * radius;

              return (
                <button
                  type="button"
                  key={label}
                  className="dna-node"
                  style={{ '--dna-node-transform': `translate(${x}px, ${y}px)` }}
                  onClick={() => {
                    setSelectedDnaNode(label);
                    setActiveModal('dna');
                  }}
                >
                  {label}
                </button>
              );
            })}
          </div>
        </section>
        )}

        {activePage === 2 && (
        <section className="section-block">
          <div className="section-heading split-heading">
            <div>
              <p className="eyebrow">PRECEDENT DISCOVERY</p>
              <h2>Find what matters.</h2>
            </div>
            <span className="small-badge">AI ranked</span>
          </div>

          <div className="search-sequence">
            {['Analyze Facts', 'Identify Issues', 'Map Laws', 'Find Precedents', 'Compare Context'].map((step) => (
              <button
                key={step}
                type="button"
                onClick={() => setActiveModal('upload')}
                aria-label={`${step}: upload a case to start analysis`}
              >
                {step}
              </button>
            ))}
          </div>
          <p className="search-sequence-hint">Choose a step to upload a case and run the full analysis.</p>

          <div className="precedent-list-wrap">
            {precedentData.map((item, index) => (
              <article key={item.name} className="precedent-card">
                <div className="precedent-header">
                  <span className="case-index">0{index + 1}</span>
                  <span className="tag">{item.tag}</span>
                </div>
                <h3>{item.name}</h3>
                <p>{item.court}</p>
                <div className="relevance-block">
                  <div className="relevance-label-row">
                    <span>Demo topic indicator</span>
                    <strong>{item.relevance}%</strong>
                  </div>
                  <div className="progress-bar">
                    <span style={{ width: `${item.relevance}%` }} />
                  </div>
                </div>
                <div className="reason-box">
                  <span>Why it matters</span>
                  <p>{item.reason}</p>
                </div>
                <button
                  className="inline-action"
                  onClick={() => {
                    setSelectedCase(item);
                    setActiveModal('case');
                  }}
                >
                  Explore Case
                </button>
              </article>
            ))}
          </div>
        </section>
        )}

        {activePage === 3 && (
          <>
        <section className="section-block reasoning-block">
          <div className="section-heading">
            <p className="eyebrow">JUDICIAL REASONING MAP</p>
            <h2>Trace the reasoning from fact to conclusion.</h2>
          </div>

          <div className="reasoning-pipeline">
            {reasoningFlow.map((step, index) => (
              <div key={step.label} className="pipeline-node">
                <button
                  type="button"
                  className={`pipeline-label ${selectedReasoningStep === step.label ? 'active' : ''}`}
                  aria-pressed={selectedReasoningStep === step.label}
                  onClick={() => setSelectedReasoningStep(step.label)}
                >
                  {step.label}
                </button>
                {index < reasoningFlow.length - 1 && <span className="pipeline-arrow">↓</span>}
              </div>
            ))}
          </div>
          {selectedReasoningStep ? (
            <div className="reasoning-step-detail" aria-live="polite">
              <strong>{selectedReasoningStep}</strong>
              {documentAnalysis ? (
                <>
                  <p className="reasoning-source">Source: {documentAnalysis.fileName}</p>
                  {documentAnalysis.steps[selectedReasoningData?.key]?.length ? (
                    <ul>
                      {documentAnalysis.steps[selectedReasoningData?.key].map((excerpt, index) => (
                        <li key={`${selectedReasoningStep}-${index}`}>{excerpt}</li>
                      ))}
                    </ul>
                  ) : (
                    <p>No matching passage was detected in the uploaded document. Review the source text manually.</p>
                  )}
                </>
              ) : (
                <>
                  <p className="reasoning-source">Illustrative fictional demo case</p>
                  <ul>
                    {demoReasoningSteps[selectedReasoningData?.key]?.map((excerpt) => (
                      <li key={excerpt}>{excerpt}</li>
                    ))}
                  </ul>
                  <button className="ghost-btn" type="button" onClick={() => setActiveModal('upload')}>
                    Analyze your own judgment
                  </button>
                  <span>Demo content only; verify facts and legal authorities against original sources.</span>
                </>
              )}
              {documentAnalysis && <span>Extracted passages are suggestions, not verified legal advice.</span>}
            </div>
          ) : (
            <p className="reasoning-step-hint">
              Select a step to inspect passages extracted from an uploaded judgment.
            </p>
          )}
        </section>

        <section className="section-block stress-test-block">
          <div className="section-heading split-heading">
            <div>
              <p className="eyebrow">TWO-SIDED CASE ANALYSIS</p>
              <h2>Argument stress test</h2>
              <p className="stress-intro">Switch perspectives to check which extracted issues each side must answer. This is a structured review aid, not a prediction of the court’s decision.</p>
            </div>
            <div className="stress-switch" role="group" aria-label="Choose argument perspective">
              <button type="button" className={stressTestSide === 'petitioner' ? 'active' : ''} aria-pressed={stressTestSide === 'petitioner'} onClick={() => setStressTestSide('petitioner')}>Petitioner</button>
              <button type="button" className={stressTestSide === 'respondent' ? 'active' : ''} aria-pressed={stressTestSide === 'respondent'} onClick={() => setStressTestSide('respondent')}>Respondent</button>
            </div>
          </div>
          {documentAnalysis ? (
            <div className="stress-grid" aria-live="polite">
              <article className="stress-card">
                <span className="mini-label">{stressTestSide === 'petitioner' ? 'Build the challenge' : 'Answer the challenge'}</span>
                <h3>{stressTestSide === 'petitioner' ? 'What supports the claim?' : 'What could distinguish or rebut it?'}</h3>
                <ul>
                  {(documentAnalysis.steps.facts || []).slice(0, 3).map((fact, index) => <li key={`fact-${index}`}>{fact}</li>)}
                  {!documentAnalysis.steps.facts?.length && <li>No supporting fact passage was detected. Check the original document.</li>}
                </ul>
              </article>
              <article className="stress-card stress-card-question">
                <span className="mini-label">Pressure points</span>
                <h3>Questions to test before relying on this position</h3>
                <ul>
                  {(documentAnalysis.steps.issues || []).slice(0, 3).map((issue, index) => (
                    <li key={`issue-${index}`}>{stressTestSide === 'petitioner' ? `What record proves the factual premise behind: ${issue}` : `What response or record addresses the opposing issue: ${issue}`}</li>
                  ))}
                  {!documentAnalysis.steps.issues?.length && <li>What material issue is missing from the extracted analysis, and where is it addressed in the original?</li>}
                </ul>
              </article>
            </div>
          ) : (
            <div className="stress-empty">
              <p>Upload a judgment to stress-test arguments against its extracted facts and issues.</p>
              <button type="button" className="ghost-btn" onClick={() => setActiveModal('upload')}>Analyze a judgment</button>
            </div>
          )}
          <p className="stress-source">{documentAnalysis ? `Based on extracted passages from ${documentAnalysis.fileName}. Confirm every point in the source document.` : 'No case document is loaded.'}</p>
        </section>

        <section className="section-block coverage-audit">
          <div className="section-heading split-heading">
            <div>
              <p className="eyebrow">DOCUMENT QUALITY CHECK</p>
              <h2>Issue coverage audit</h2>
              <p className="stress-intro">See which legal-analysis layers the document parser found before you rely on a summary.</p>
            </div>
            {documentAnalysis && <span className="small-badge">{documentAnalysis.fileName}</span>}
          </div>
          {documentAnalysis ? (
            <>
              <div className="coverage-grid">
                {[
                  ['Facts', 'facts'], ['Legal issues', 'issues'], ['Laws & provisions', 'laws'],
                  ['Precedents', 'precedents'], ['Reasoning', 'reasoning'], ['Conclusion', 'conclusion'],
                ].map(([label, key]) => {
                  const count = documentAnalysis.steps[key]?.length || 0;
                  return <div className={`coverage-cell ${count ? 'found' : 'missing'}`} key={key}>
                    <span>{label}</span><strong>{count ? `${count} passage${count === 1 ? '' : 's'}` : 'Review manually'}</strong>
                    <i aria-hidden="true"><b style={{ width: `${Math.min(count, 4) * 25}%` }} /></i>
                  </div>;
                })}
              </div>
              <p className="coverage-footnote">Counts show extracted passages only. They do not measure legal completeness or correctness.</p>
            </>
          ) : (
            <div className="stress-empty">
              <p>Upload a judgment to see which analysis categories may need closer review.</p>
              <button type="button" className="ghost-btn" onClick={() => setActiveModal('upload')}>Analyze a judgment</button>
            </div>
          )}
        </section>

        <section className="section-block case-assistant-section">
          <div className="section-heading">
            <p className="eyebrow">ASK YOUR DOCUMENT</p>
            <h2>Questions about this case</h2>
            <p className="stress-intro">Search only the uploaded judgment and inspect the passages used to answer.</p>
          </div>
          {documentAnalysis ? (
            <>
              <form className="case-question-form" onSubmit={askUploadedCase}>
                <input aria-label="Question about uploaded judgment" value={caseQuestion} onChange={(event) => setCaseQuestion(event.target.value)} placeholder="Ask about a fact, issue, order, or legal provision…" />
                <button className="primary-btn" type="submit" disabled={isAskingCaseQuestion || !caseQuestion.trim()}>{isAskingCaseQuestion ? 'Searching…' : 'Ask this case'}</button>
              </form>
              {caseQuestionError && <p className="error-message" role="alert">{caseQuestionError}</p>}
              {caseQuestionAnswer && (
                <div className="case-answer" aria-live="polite">
                  <p>{caseQuestionAnswer.answer}</p>
                  {caseQuestionAnswer.citations?.length ? (
                    <div className="case-answer-sources"><strong>Passages from {documentAnalysis.fileName}</strong>
                      {caseQuestionAnswer.citations.map((citation, index) => <blockquote key={`${citation.chunk_index}-${index}`}>
                        <p>{citation.excerpt}</p><small>Passage {citation.chunk_index + 1}</small>
                      </blockquote>)}
                    </div>
                  ) : <p className="coverage-footnote">No matching passage was found in this document. Try different wording or review the source manually.</p>}
                </div>
              )}
            </>
          ) : (
            <div className="stress-empty"><p>Upload a judgment first to ask questions grounded in that document.</p><button type="button" className="ghost-btn" onClick={() => setActiveModal('upload')}>Analyze a judgment</button></div>
          )}
          <p className="coverage-footnote">Answers quote retrieved text; they are not legal conclusions. Verify each passage in the original document.</p>
        </section>

        <div className="document-tools-grid">
          <section className="section-block document-timeline">
            <div className="section-heading"><p className="eyebrow">DATES & EVENTS</p><h2>Case timeline</h2></div>
            {documentAnalysis ? (documentAnalysis.timeline?.length ? (
              <ol className="timeline-list">{documentAnalysis.timeline.map((entry, index) => <li key={`${entry.date}-${index}`}><time>{entry.date}</time><p>{entry.event}</p></li>)}</ol>
            ) : <p className="coverage-footnote">No full dates were detected. Check the source manually.</p>) : <p className="coverage-footnote">Upload a judgment to extract dated events.</p>}
            {documentAnalysis && <p className="coverage-footnote">Events are sentences containing detected dates; ordering and context should be checked against the original.</p>}
          </section>

          <section className="section-block document-glossary">
            <div className="section-heading"><p className="eyebrow">PLAIN-LANGUAGE GUIDE</p><h2>Legal terms in this document</h2></div>
            {documentAnalysis ? (documentAnalysis.glossary?.length ? (
              <dl className="glossary-list">{documentAnalysis.glossary.map((item) => <div key={item.term}><dt>{item.term}</dt><dd>{item.definition}</dd></div>)}</dl>
            ) : <p className="coverage-footnote">No terms from the built-in glossary were detected.</p>) : <p className="coverage-footnote">Upload a judgment to see definitions for selected legal terms it contains.</p>}
            <p className="coverage-footnote">Definitions are general explanations; meaning can depend on context and applicable law.</p>
          </section>
        </div>

        <section className="section-block review-checklist">
          <div className="section-heading split-heading"><div><p className="eyebrow">HUMAN REVIEW</p><h2>Case review checklist</h2><p className="stress-intro">Track items to confirm in the original judgment before relying on the analysis.</p></div>{documentAnalysis && <span className="small-badge">{checkedReviewItems.length}/{documentAnalysis.reviewChecklist?.length || 0} checked</span>}</div>
          {documentAnalysis ? (
            <ul className="review-checklist-list">{(documentAnalysis.reviewChecklist || []).map((item, index) => <li key={`${item.item}-${index}`}>
              <label><input type="checkbox" checked={checkedReviewItems.includes(index)} onChange={() => setCheckedReviewItems((checked) => checked.includes(index) ? checked.filter((value) => value !== index) : [...checked, index])} /><span>{item.item}</span></label><small>{item.status}</small>
            </li>)}</ul>
          ) : <div className="stress-empty"><p>Upload a judgment to create a review checklist from the extracted content.</p><button type="button" className="ghost-btn" onClick={() => setActiveModal('upload')}>Analyze a judgment</button></div>}
          <p className="coverage-footnote">Checklist items are prompts for human review, not findings that a document is legally complete or incomplete.</p>
        </section>

        <section className="section-block document-compare">
          <div className="section-heading">
            <p className="eyebrow">SIDE-BY-SIDE REVIEW</p>
            <h2>Compare your judgments</h2>
            <p className="stress-intro">Compare two built-in sample judgments or choose documents from your account.</p>
          </div>
          {accessToken ? (
            <>
              {userDocuments.length > 0 && <div className="document-vault"><strong>Your uploaded judgments</strong>{userDocuments.map((document) => <div className="vault-row" key={document.id}><span>{document.file_name}<small>{document.status}</small></span><button type="button" className="text-action" onClick={() => deleteUserDocument(document.id)}>Delete</button></div>)}</div>}
              <div className="compare-controls">
                {[0, 1].map((index) => (
                  <label key={index}>Document {index === 0 ? 'A' : 'B'}
                    <select value={compareIds[index]} onChange={(event) => setCompareIds((ids) => ids.map((id, slot) => slot === index ? event.target.value : id))}>
                      <option value="">Choose a judgment</option>
                      <optgroup label="Built-in sample judgments">
                        {comparisonSamples.map((document) => <option key={document.id} value={document.id}>{document.file_name}</option>)}
                      </optgroup>
                      {userDocuments.length > 0 && <optgroup label="Your uploaded judgments">
                        {userDocuments.map((document) => <option key={document.id} value={document.id}>{document.file_name}</option>)}
                      </optgroup>}
                    </select>
                  </label>
                ))}
                <button className="primary-btn" type="button" onClick={compareDocuments} disabled={isComparing}>{isComparing ? 'Comparing…' : 'Compare documents'}</button>
              </div>
              {compareError && <p className="error-message" role="alert">{compareError}</p>}
              {documentComparison && <div className="comparison-result" aria-live="polite">
                <p><strong>{documentComparison.document_a}</strong> vs <strong>{documentComparison.document_b}</strong></p>
                <p className="coverage-footnote">{documentComparison.comparison_method}. {documentComparison.limitations}</p>
                <div className="comparison-grid">{Object.entries(documentComparison.categories).map(([category, details]) => (
                  <article className="stress-card" key={category}><h3>{category}</h3>
                    <p><strong>Shared exact passages ({details.shared_passages.length})</strong></p>
                    {details.shared_passages.length ? <ul>{details.shared_passages.map((passage) => <li key={passage}>{passage}</li>)}</ul> : <p>No identical extracted passages.</p>}
                    <details><summary>Unique passages by document</summary>
                      <p><strong>Only in A</strong></p><ul>{details.only_in_first.map((passage) => <li key={passage}>{passage}</li>)}</ul>
                      <p><strong>Only in B</strong></p><ul>{details.only_in_second.map((passage) => <li key={passage}>{passage}</li>)}</ul>
                    </details>
                  </article>
                ))}</div>
              </div>}
              {!userDocuments.length && <p className="empty-results">Upload judgments to your account to compare them here.</p>}
            </>
          ) : <div className="stress-empty"><p>Sign in to compare documents in your private workspace.</p><button className="ghost-btn" onClick={() => openAuth()}>Log in</button></div>}
        </section>

        <section className="section-block radar-block">
          <div className="section-heading split-heading">
            <div>
              <p className="eyebrow">CONTRADICTION RADAR</p>
              <h2>See where the authority diverges.</h2>
            </div>
            <span className="small-badge">Conflict analysis</span>
          </div>

          <div className="radar-shell">
            <div className="radar-ring ring-one" />
            <div className="radar-ring ring-two" />
            <div className="radar-center">CURRENT LEGAL ISSUE</div>
            {radarCaseData.map((caseData, index) => {
              const angle = (index / radarCaseData.length) * Math.PI * 2 - Math.PI / 2;
              const radius = 170;
              const x = Math.cos(angle) * radius;
              const y = Math.sin(angle) * radius;

              return (
                <button
                  key={caseData.label}
                  type="button"
                  className="radar-node"
                  style={{ transform: `translate(${x}px, ${y}px)` }}
                  title={caseData.name}
                  aria-label={`Explore ${caseData.label}: ${caseData.name}`}
                  onClick={() => {
                    setSelectedCase(caseData);
                    setActiveModal('case');
                  }}
                >
                  {caseData.label}
                </button>
              );
            })}
          </div>
        </section>
          </>
        )}

        {activePage === 4 && (
          <>
        <section className="live-insight-panel" id="research">
          <div className="insight-header">
            <div>
              <p className="eyebrow">AI INTERPRETATION</p>
              <h2>Grounded legal reasoning</h2>
            </div>
            <span className={`small-badge ${ragCitations.length ? 'success' : ''}`}>
              {isSearching ? 'Searching sources' : ragCitations.length ? 'Source-backed answer' : 'No source citations'}
            </span>
          </div>

          <div className="insight-grid">
            <div className="insight-copy">
              <p>{ragAnswer || ragError}</p>
              {searchError && <p className="error-message" role="alert">{searchError}</p>}
              {ragError && <p className="error-message" role="alert">{ragError}</p>}
              <form className="insight-search-box" onSubmit={handleSearch}>
                <input
                  ref={searchInputRef}
                  value={searchQuery}
                  onChange={(event) => setSearchQuery(event.target.value)}
                  placeholder="Describe the legal issue you're researching..."
                  aria-label="Legal research question"
                  required
                />
                <button className="primary-btn" type="submit" disabled={isSearching || !searchQuery.trim()}>
                  {isSearching ? 'Searching...' : 'Search Intelligence'}
                </button>
              </form>
            </div>

            <div className="insight-side">
              <div className="source-box">
                <span className="mini-label">Source</span>
                <strong>{ragCitations[0]?.document_title || (isSearching ? 'Searching indexed sources...' : 'No matching source')}</strong>
                {ragCitations[0]?.source_type && <small className="citation-location">{ragCitations[0].source_type}</small>}
                <p>{ragCitations[0]?.excerpt || (ragError ? 'Source details could not be loaded.' : 'No indexed passage matched this question.')}</p>
                {ragCitations[0]?.source_url && <a className="citation-link" href={ragCitations[0].source_url} target="_blank" rel="noreferrer">Open source record ↗</a>}
                {ragCitations[0]?.chunk_index !== undefined && <small className="citation-location">Indexed passage {ragCitations[0].chunk_index + 1}</small>}
              </div>

              <div className="result-panel">
                <strong>Top precedents</strong>
                <ul>
                  {precedents.slice(0, 2).map((caseItem) => (
                    <li key={caseItem.name}>
                      <span>{caseItem.name}</span>
                      <em>{caseItem.score}</em>
                    </li>
                  ))}
                </ul>
                {!precedents.length && (
                  <p className="empty-results">
                    {searchError ? 'Search results are unavailable.' : isSearching ? 'Finding relevant cases...' : 'No matching precedents found.'}
                  </p>
                )}
              </div>
            </div>
          </div>
        </section>

        <section className="section-block research-notebook">
          <div className="split-heading">
            <div><p className="eyebrow">YOUR WORKSPACE</p><h2>Research notebook</h2></div>
            <button className="ghost-btn" onClick={saveCurrentResearch} disabled={isSearching || savedResearch.some((item) => item.query === submittedQuery)}>
              {savedResearch.some((item) => item.query === submittedQuery) ? 'Saved to notebook' : 'Save this research'}
            </button>
          </div>
          <p className="notebook-description">Keep useful questions, answers, and source references in this browser.</p>
          {savedResearch.length ? (
            <div className="notebook-list">
              {savedResearch.map((item) => (
                <article className="notebook-item" key={item.id}>
                  <div><span className="mini-label">{new Date(item.savedAt).toLocaleDateString()}</span><h3>{item.query}</h3>
                    <p>{item.answer}</p>
                    <small>{item.citations?.length || 0} sources · {item.precedents?.length || 0} cases</small>
                  </div>
                  <div className="notebook-actions">
                    <button className="ghost-btn" onClick={() => { setSearchQuery(item.query); setSubmittedQuery(item.query); setSearchVersion((v) => v + 1); window.scrollTo({ top: 0, behavior: 'smooth' }); }}>Reopen</button>
                    <button className="text-action" onClick={() => setSavedResearch((items) => items.filter((saved) => saved.id !== item.id))}>Remove</button>
                  </div>
                </article>
              ))}
            </div>
          ) : <p className="empty-results">Your notebook is empty. Save a completed research search to keep it here.</p>}
        </section>

        <section className="final-cta">
          <div>
            <p className="eyebrow">LEGAL RESEARCH, REIMAGINED</p>
            <h2>Turn legal complexity into clear intelligence.</h2>
          </div>
          <button className="primary-btn large" onClick={() => setActiveModal('upload')}>Analyze a Case</button>
        </section>
          </>
        )}

        <nav className="page-pagination" aria-label="Workspace page navigation">
          <button
            className="ghost-btn"
            onClick={() => navigateToPage(activePage - 1)}
            disabled={activePage === 0}
          >
            ← Previous
          </button>
          <div className="pagination-dots" aria-label={`Page ${activePage + 1} of ${appPages.length}`}>
            {appPages.map((page, index) => (
              <button
                key={page.shortTitle}
                className={`pagination-dot ${activePage === index ? 'active' : ''}`}
                aria-label={`Go to ${page.shortTitle}`}
                aria-current={activePage === index ? 'page' : undefined}
                onClick={() => navigateToPage(index)}
              />
            ))}
          </div>
          <button
            className="primary-btn"
            onClick={() => navigateToPage(activePage + 1)}
            disabled={activePage === appPages.length - 1}
          >
            Next →
          </button>
        </nav>
      </main>

      <section className={`assistant-widget ${assistantOpen ? 'is-open' : ''}`} aria-label="LegalLens personal assistant">
        {assistantOpen && (
          <div className="assistant-panel" role="dialog" aria-label="Personal assistant chat">
            <header className="assistant-header">
              <div className="assistant-avatar" aria-hidden="true">L</div>
              <div><strong>LegalLens guide</strong><span>Here to help you find your way</span></div>
              <button type="button" className="assistant-close" aria-label="Close assistant" onClick={() => setAssistantOpen(false)}>×</button>
            </header>
            <div className="assistant-messages" ref={assistantMessagesRef} aria-live="polite">
              {assistantMessages.map((message) => (
                <div className={`assistant-message ${message.role}`} key={message.id}>
                  <p>{message.text}</p>
                  {message.action && <button type="button" className="assistant-action" onClick={() => followAssistantAction(message)}>{message.action} →</button>}
                </div>
              ))}
            </div>
            {assistantMessages.length === 1 && (
              <div className="assistant-suggestions" aria-label="Suggested questions">
                {['Where do I upload a document?', 'What is Case DNA?', 'How do I find precedents?'].map((suggestion) => (
                  <button type="button" key={suggestion} onClick={() => submitAssistantQuestion(suggestion)}>{suggestion}</button>
                ))}
              </div>
            )}
            <form className="assistant-form" onSubmit={(event) => { event.preventDefault(); submitAssistantQuestion(); }}>
              <input aria-label="Ask the LegalLens guide" placeholder="Ask me anything about LegalLens…" value={assistantInput} onChange={(event) => setAssistantInput(event.target.value)} />
              <button type="submit" aria-label="Send message" disabled={!assistantInput.trim()}>↑</button>
            </form>
            <p className="assistant-footnote">Product guidance only · Verify legal information with authoritative sources.</p>
          </div>
        )}
        <button type="button" className="assistant-launcher" aria-expanded={assistantOpen} onClick={() => setAssistantOpen((open) => !open)}>
          <span aria-hidden="true">{assistantOpen ? '×' : '✦'}</span>{assistantOpen ? 'Close guide' : 'Need a guide?'}
        </button>
      </section>

      {activeModal === 'demo' && (
        <Modal title="Explore the LegalLens demo" onClose={() => setActiveModal('')}>
          <p>Try the live research panel to search legal issues, review matching precedents, and inspect passages from the indexed sources.</p>
          <button className="primary-btn" onClick={() => { setActiveModal(''); focusResearch(); }}>Try legal research</button>
        </Modal>
      )}

      {activeModal === 'pricing' && (
        <Modal title="Pricing" onClose={() => setActiveModal('')}>
          <p>Pricing has not been published for this project yet. You can explore the current research demo without creating an account.</p>
          <button className="primary-btn" onClick={() => { setActiveModal(''); focusResearch(); }}>Explore the demo</button>
        </Modal>
      )}

      {activeModal === 'case' && selectedCase && (
        <Modal title={selectedCase.name} onClose={() => setActiveModal('')}>
          <dl className="case-details">
            <div><dt>Court and year</dt><dd>{selectedCase.court}</dd></div>
            <div><dt>Legal topic</dt><dd>{selectedCase.tag}</dd></div>
            {selectedCase.relevance !== undefined && (
              <div><dt>Demo topic indicator</dt><dd>{selectedCase.relevance}%</dd></div>
            )}
            <div><dt>Why it matters</dt><dd>{selectedCase.reason}</dd></div>
          </dl>
          <p className="modal-note">These demo links do not establish that the cases conflict. Verify authorities against their official sources; this is not legal advice.</p>
          <a
            className="case-source-link"
            href={getCaseSearchUrl(selectedCase.name, selectedCase.court)}
            target="_blank"
            rel="noreferrer"
          >
            Find the full judgment on Indian Kanoon ↗
          </a>
          <p className="case-source-url">
            {getCaseSearchUrl(selectedCase.name, selectedCase.court).replace(/^https:\/\//, '')}
          </p>
          <button className="primary-btn" onClick={() => { setActiveModal(''); focusResearch(); }}>Search related issues</button>
        </Modal>
      )}

      {activeModal === 'dna' && selectedDnaNode && (
        <Modal title={dnaNodeDetails[selectedDnaNode].title} onClose={() => setActiveModal('')}>
          <p>{dnaNodeDetails[selectedDnaNode].detail}</p>
          <p className="modal-note">Demo content for exploration only; verify case facts and legal authorities against the original documents.</p>
        </Modal>
      )}

      {activeModal === 'auth' && (
        <Modal title={authMode === 'register' ? 'Create an account' : 'Sign in to LegalLens'} onClose={() => setActiveModal('')}>
          <form className="modal-form" onSubmit={handleAuthSubmit}>
            {authMode === 'register' && (
              <label>
                Full name
                <input
                  autoComplete="name"
                  value={authForm.full_name}
                  onChange={(event) => setAuthForm({ ...authForm, full_name: event.target.value })}
                  required
                />
              </label>
            )}
            <label>
              Email
              <input
                type="email"
                autoComplete="email"
                value={authForm.email}
                onChange={(event) => setAuthForm({ ...authForm, email: event.target.value })}
                required
              />
            </label>
            <label>
              Password
              <input
                type="password"
                autoComplete={authMode === 'register' ? 'new-password' : 'current-password'}
                value={authForm.password}
                onChange={(event) => setAuthForm({ ...authForm, password: event.target.value })}
                required
              />
            </label>
            {authError && <p className="error-message" role="alert">{authError}</p>}
            {authMessage && <p className="success-message" role="status">{authMessage}</p>}
            <button className="primary-btn" type="submit" disabled={isAuthenticating}>
              {isAuthenticating ? 'Please wait...' : authMode === 'register' ? 'Create account' : 'Sign in'}
            </button>
          </form>
          <p className="modal-switch">
            {authMode === 'register' ? 'Already have an account?' : 'New to LegalLens?'}{' '}
            <button
              className="text-action"
              onClick={() => {
                setAuthMode(authMode === 'register' ? 'login' : 'register');
                setAuthError('');
                setAuthMessage('');
              }}
            >
              {authMode === 'register' ? 'Sign in' : 'Create an account'}
            </button>
          </p>
          {accessToken && (
            <button className="ghost-btn" onClick={() => { setActiveModal('upload'); setReturnToUpload(false); }}>
              Continue to document upload
            </button>
          )}
        </Modal>
      )}

      {activeModal === 'upload' && (
        <Modal title="Analyze a legal document" onClose={() => setActiveModal('')}>
          <div className="sample-downloads">
            <h3>Download a sample document</h3>
            <p>These fictional text files are provided for testing upload and extraction. They are not real judgments or legal advice.</p>
            <ul>
              <li><a href="/sample-documents/sample-detention-review.txt" download>Detention review sample</a></li>
              <li><a href="/sample-documents/sample-contract-dispute.txt" download>Contract dispute sample</a></li>
              <li><a href="/sample-documents/sample-privacy-appeal.txt" download>Privacy appeal sample</a></li>
            </ul>
          </div>
          {!accessToken ? (
            <>
              <p>Sign in or create an account to upload and analyze a document. You can download the samples above without signing in.</p>
              <div className="modal-actions">
                <button className="primary-btn" onClick={() => openAuth('login', true)}>Sign in to continue</button>
                <button className="ghost-btn" onClick={() => openAuth('register', true)}>Create account</button>
              </div>
            </>
          ) : (
            <form className="modal-form" onSubmit={handleUpload}>
              <p>Upload a PDF, DOCX, TXT, PNG, or JPG file (maximum 20 MB).</p>
              <label>
                Choose document
                <input
                  type="file"
                  accept=".pdf,.docx,.txt,.png,.jpg,.jpeg"
                  onChange={(event) => {
                    setSelectedFile(event.target.files?.[0] || null);
                    setUploadError('');
                    setUploadResult(null);
                  }}
                  required
                />
              </label>
              {uploadError && <p className="error-message" role="alert">{uploadError}</p>}
              {uploadResult && (
                <div className="upload-result" role="status">
                  <strong>Document uploaded</strong>
                  <p>Status: {uploadResult.status}</p>
                  {uploadResult.analysis_note && <p className="analysis-note">{uploadResult.analysis_note}</p>}
                  {uploadResult.summary && (
                    <div className="upload-analysis-section">
                      <h3>Case summary</h3>
                      <p>{uploadResult.summary}</p>
                    </div>
                  )}
                  <div className="upload-analysis-section citation-checker">
                    <h3>Citation check</h3>
                    <p>{uploadResult.citation_check_note || 'Likely citations detected by text patterns. Verify every reference against an authoritative source.'}</p>
                    {uploadResult.citations?.length ? (
                      <ul className="citation-check-list">
                        {uploadResult.citations.map((citation, index) => (
                          <li key={`${citation.type}-${citation.citation}-${index}`}>
                            <div className="citation-check-heading">
                              <strong>{citation.citation}</strong>
                              <span className={citation.status === 'Check citation details' ? 'citation-status review' : 'citation-status'}>{citation.status}</span>
                            </div>
                            <small>{citation.type}</small>
                            <p>{citation.note}</p>
                            {citation.excerpt && <blockquote>{citation.excerpt}</blockquote>}
                            {citation.lookup_url && <a href={citation.lookup_url} target="_blank" rel="noreferrer">Search for this reference ↗</a>}
                          </li>
                        ))}
                      </ul>
                    ) : (
                      <p>No likely case or provision citations were detected. Check the document manually, especially if it was scanned or OCR processed.</p>
                    )}
                  </div>
                  <div className="brief-export-callout">
                    <div className="brief-export-copy"><strong>Case review brief</strong><p>Download a polished, structured report with case details, analysis, timeline, citations, glossary, and review checklist.</p></div>
                    <div className="brief-export-actions">
                      <button className="primary-btn" type="button" onClick={() => downloadCaseBrief('pdf')} disabled={Boolean(downloadingBrief)}>{downloadingBrief === 'pdf' ? 'Preparing PDF…' : 'Download PDF'}</button>
                      <button className="ghost-btn" type="button" onClick={() => downloadCaseBrief('docx')} disabled={Boolean(downloadingBrief)}>{downloadingBrief === 'docx' ? 'Preparing Word…' : 'Download Word (.docx)'}</button>
                    </div>
                  </div>
                  {briefDownloadError && <p className="error-message" role="alert">{briefDownloadError}</p>}
                  {uploadResult.parties?.length > 0 && (
                    <div className="upload-analysis-section">
                      <h3>Cases found for named parties</h3>
                      <ul className="party-case-counts">
                        {uploadResult.parties.map((party) => (
                          <li key={party.name}>
                            <strong>{party.name}</strong>: {party.case_count} {party.case_count === 1 ? 'case' : 'cases'}
                          </li>
                        ))}
                      </ul>
                      <p className="case-count-scope">{uploadResult.case_count_scope}. This is not a count of every court case.</p>
                    </div>
                  )}
                  <div className="upload-analysis-section">
                    <h3>Similar cases</h3>
                    <p>These are candidates from the bundled judgment library, ranked by topic phrase overlap. Verify each against its source record.</p>
                    {uploadResult.similar_cases?.length ? (
                      <ul className="similar-case-list">
                        {uploadResult.similar_cases.map((caseItem) => (
                          <li key={caseItem.case_name}>
                            <strong>{caseItem.case_name}</strong>
                            <span>{caseItem.court} · {caseItem.year} · Topics: {(caseItem.matched_topics || []).join(', ') || 'not available'}</span>
                            {caseItem.source_type && <small>{caseItem.source_type}</small>}
                            <p>{caseItem.summary}</p>
                            <a href={caseItem.source_record_url || caseItem.source_url} target="_blank" rel="noreferrer">
                              Find full case file
                            </a>
                          </li>
                        ))}
                      </ul>
                    ) : (
                      <p>No similar cases were found in the available library.</p>
                    )}
                  </div>
                  <button
                    className="ghost-btn"
                    type="button"
                    onClick={() => {
                      setActiveModal('');
                      setSelectedReasoningStep('Fact');
                      navigateToPage(3);
                    }}
                  >
                    View reasoning map
                  </button>
                </div>
              )}
              <button className="primary-btn" type="submit" disabled={isUploading}>
                {isUploading ? 'Uploading...' : 'Upload and analyze'}
              </button>
            </form>
          )}
        </Modal>
      )}
    </div>
  );
}

function Modal({ title, onClose, children }) {
  return (
    <div
      className="modal-backdrop"
      onMouseDown={(event) => {
        if (event.target === event.currentTarget) onClose();
      }}
    >
      <section className="modal-card" role="dialog" aria-modal="true" aria-labelledby="modal-title">
        <div className="modal-header">
          <h2 id="modal-title">{title}</h2>
          <button className="modal-close" aria-label="Close dialog" onClick={onClose}>×</button>
        </div>
        <div className="modal-content">{children}</div>
      </section>
    </div>
  );
}

export default App;
