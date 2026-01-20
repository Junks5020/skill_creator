import { useState } from 'react';
import { FileText, Github, FileUp, Sparkles, Package, CheckCircle, Loader2, AlertCircle } from 'lucide-react';

type SourceType = 'documentation' | 'github' | 'pdf' | 'unified';
type WorkflowStep = 'source' | 'configure' | 'scrape' | 'enhance' | 'package' | 'complete';

interface ProjectData {
  name: string;
  description: string;
  sourceType: SourceType;
}

interface ConfigData {
  // Documentation
  base_url?: string;
  max_pages?: number;
  rate_limit?: number;
  selectors?: {
    main_content?: string;
    title?: string;
    code_blocks?: string;
  };
  url_patterns?: {
    include?: string[];
    exclude?: string[];
  };
  // GitHub
  github_repo?: string;
  include_code?: boolean;
  // PDF
  pdf_path?: string;
}

export default function CreateSkill() {
  const [currentStep, setCurrentStep] = useState<WorkflowStep>('source');
  const [projectData, setProjectData] = useState<ProjectData>({
    name: '',
    description: '',
    sourceType: 'documentation',
  });
  const [configData, setConfigData] = useState<ConfigData>({});
  const [projectId, setProjectId] = useState<string>('');
  const [scrapingJobId, setScrapingJobId] = useState<string>('');
  const [enhancementJobId, setEnhancementJobId] = useState<string>('');
  const [skillId, setSkillId] = useState<string>('');
  const [progress, setProgress] = useState(0);
  const [logs, setLogs] = useState<string[]>([]);
  const [aiOutput, setAiOutput] = useState<string>('');
  const [error, setError] = useState<string>('');

  const steps = [
    { id: 'source', label: 'Choose Source', icon: FileText },
    { id: 'configure', label: 'Configure', icon: Sparkles },
    { id: 'scrape', label: 'Scrape Content', icon: Loader2 },
    { id: 'enhance', label: 'AI Enhancement', icon: Sparkles },
    { id: 'package', label: 'Package Skill', icon: Package },
    { id: 'complete', label: 'Complete', icon: CheckCircle },
  ];

  const sourceTypes = [
    {
      type: 'documentation' as SourceType,
      icon: FileText,
      title: 'Documentation',
      description: 'Scrape content from documentation websites',
      color: 'from-blue-500 to-cyan-500',
    },
    {
      type: 'github' as SourceType,
      icon: Github,
      title: 'GitHub Repository',
      description: 'Extract content from GitHub repositories',
      color: 'from-purple-500 to-pink-500',
    },
    {
      type: 'pdf' as SourceType,
      icon: FileUp,
      title: 'PDF Document',
      description: 'Extract content from PDF files',
      color: 'from-green-500 to-emerald-500',
    },
  ];

  const addLog = (message: string) => {
    setLogs((prev) => [...prev, `[${new Date().toLocaleTimeString()}] ${message}`]);
  };

  const createProject = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/v1/projects', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(projectData),
      });
      const project = await response.json();
      setProjectId(project.id);
      addLog(`Project created: ${project.name}`);
      return project.id;
    } catch (err) {
      setError('Failed to create project');
      throw err;
    }
  };

  const startScraping = async (projId: string) => {
    try {
      setCurrentStep('scrape');
      setProgress(0);
      addLog('Starting scraping job...');

      const response = await fetch('http://localhost:8000/api/v1/workflow/scrape/start', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          project_id: projId,
          source_type: projectData.sourceType,
          config_json: configData,
        }),
      });
      const job = await response.json();
      setScrapingJobId(job.id);
      addLog(`Scraping job created: ${job.id}`);

      // Execute scraping with SSE
      const eventSource = new EventSource(
        `http://localhost:8000/api/v1/workflow/scrape/${job.id}/execute`
      );

      eventSource.addEventListener('progress', (e) => {
        const data = JSON.parse(e.data);
        setProgress(data.progress || 0);
        addLog(data.message);
      });

      eventSource.addEventListener('error', (e) => {
        const data = JSON.parse(e.data);
        setError(data.message);
        addLog(`Error: ${data.message}`);
        eventSource.close();
      });

      eventSource.addEventListener('done', (e) => {
        const data = JSON.parse(e.data);
        addLog('Scraping completed!');
        eventSource.close();
        startEnhancement(projId, job.id);
      });

      eventSource.onerror = () => {
        eventSource.close();
      };
    } catch (err) {
      setError('Failed to start scraping');
      addLog(`Error: ${err}`);
    }
  };

  const startEnhancement = async (projId: string, scrapJobId: string) => {
    try {
      setCurrentStep('enhance');
      setProgress(0);
      setAiOutput('');
      addLog('Starting AI enhancement...');

      const response = await fetch('http://localhost:8000/api/v1/workflow/enhance/start', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          project_id: projId,
          scraping_job_id: scrapJobId,
          enhancement_mode: 'auto',
        }),
      });
      const job = await response.json();
      setEnhancementJobId(job.id);
      addLog(`Enhancement job created: ${job.id}`);

      // Execute enhancement with SSE
      const eventSource = new EventSource(
        `http://localhost:8000/api/v1/workflow/enhance/${job.id}/execute`
      );

      eventSource.addEventListener('progress', (e) => {
        const data = JSON.parse(e.data);
        setProgress(data.progress || 0);
        addLog(data.message);
      });

      eventSource.addEventListener('ai_chunk', (e) => {
        const data = JSON.parse(e.data);
        setAiOutput((prev) => prev + data.content);
      });

      eventSource.addEventListener('error', (e) => {
        const data = JSON.parse(e.data);
        setError(data.message);
        addLog(`Error: ${data.message}`);
        eventSource.close();
      });

      eventSource.addEventListener('done', (e) => {
        const data = JSON.parse(e.data);
        setSkillId(data.skill_id);
        addLog('Enhancement completed!');
        eventSource.close();
        packageSkill(data.skill_id);
      });

      eventSource.onerror = () => {
        eventSource.close();
      };
    } catch (err) {
      setError('Failed to start enhancement');
      addLog(`Error: ${err}`);
    }
  };

  const packageSkill = async (skillId: string) => {
    try {
      setCurrentStep('package');
      setProgress(0);
      addLog('Packaging skill...');

      const response = await fetch('http://localhost:8000/api/v1/workflow/package', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ skill_id: skillId }),
      });
      const result = await response.json();
      addLog('Skill packaged successfully!');
      setProgress(100);
      setCurrentStep('complete');
    } catch (err) {
      setError('Failed to package skill');
      addLog(`Error: ${err}`);
    }
  };

  const handleStartWorkflow = async () => {
    try {
      const projId = await createProject();
      await startScraping(projId);
    } catch (err) {
      console.error('Workflow error:', err);
    }
  };

  const renderSourceSelection = () => (
    <div className="space-y-6">
      <div>
        <h2 className="text-3xl font-bold text-white mb-2">Choose Your Source</h2>
        <p className="text-slate-400">Select where you want to extract content from</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {sourceTypes.map((source) => {
          const Icon = source.icon;
          const isSelected = projectData.sourceType === source.type;

          return (
            <button
              key={source.type}
              onClick={() => setProjectData({ ...projectData, sourceType: source.type })}
              className={`
                relative overflow-hidden rounded-2xl p-8 text-left transition-all duration-200
                ${isSelected
                  ? 'bg-gradient-to-br from-slate-800 to-slate-900 border-2 border-blue-500 scale-105'
                  : 'bg-slate-800/50 border border-slate-700/50 hover:scale-105'
                }
              `}
            >
              <div className={`absolute top-0 right-0 w-32 h-32 bg-gradient-to-br ${source.color} blur-3xl opacity-20`} />
              <div className="relative">
                <div className={`w-16 h-16 rounded-2xl bg-gradient-to-br ${source.color} flex items-center justify-center mb-4`}>
                  <Icon className="w-8 h-8 text-white" />
                </div>
                <h3 className="text-xl font-bold text-white mb-2">{source.title}</h3>
                <p className="text-slate-400 text-sm">{source.description}</p>
              </div>
            </button>
          );
        })}
      </div>

      <div className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-slate-300 mb-2">Project Name</label>
          <input
            type="text"
            value={projectData.name}
            onChange={(e) => setProjectData({ ...projectData, name: e.target.value })}
            placeholder="My Awesome Skill"
            className="w-full px-4 py-3 rounded-xl bg-slate-800/50 border border-slate-700/50 text-white placeholder-slate-500 focus:outline-none focus:border-blue-500 transition-colors"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-slate-300 mb-2">Description</label>
          <textarea
            value={projectData.description}
            onChange={(e) => setProjectData({ ...projectData, description: e.target.value })}
            placeholder="Describe what this skill will do..."
            rows={3}
            className="w-full px-4 py-3 rounded-xl bg-slate-800/50 border border-slate-700/50 text-white placeholder-slate-500 focus:outline-none focus:border-blue-500 transition-colors resize-none"
          />
        </div>
      </div>

      <button
        onClick={() => setCurrentStep('configure')}
        disabled={!projectData.name}
        className="w-full py-4 rounded-xl bg-gradient-to-r from-blue-500 to-purple-500 text-white font-semibold hover:from-blue-600 hover:to-purple-600 disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-200"
      >
        Continue to Configuration
      </button>
    </div>
  );

  const renderConfiguration = () => (
    <div className="space-y-6">
      <div>
        <h2 className="text-3xl font-bold text-white mb-2">Configure Source</h2>
        <p className="text-slate-400">Set up how to extract content from your source</p>
      </div>

      {projectData.sourceType === 'documentation' && (
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-slate-300 mb-2">Base URL</label>
            <input
              type="url"
              value={configData.base_url || ''}
              onChange={(e) => setConfigData({ ...configData, base_url: e.target.value })}
              placeholder="https://docs.example.com"
              className="w-full px-4 py-3 rounded-xl bg-slate-800/50 border border-slate-700/50 text-white placeholder-slate-500 focus:outline-none focus:border-blue-500"
            />
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-slate-300 mb-2">Max Pages</label>
              <input
                type="number"
                value={configData.max_pages || 100}
                onChange={(e) => setConfigData({ ...configData, max_pages: parseInt(e.target.value) })}
                className="w-full px-4 py-3 rounded-xl bg-slate-800/50 border border-slate-700/50 text-white focus:outline-none focus:border-blue-500"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-300 mb-2">Rate Limit (seconds)</label>
              <input
                type="number"
                step="0.1"
                value={configData.rate_limit || 0.5}
                onChange={(e) => setConfigData({ ...configData, rate_limit: parseFloat(e.target.value) })}
                className="w-full px-4 py-3 rounded-xl bg-slate-800/50 border border-slate-700/50 text-white focus:outline-none focus:border-blue-500"
              />
            </div>
          </div>
        </div>
      )}

      {projectData.sourceType === 'github' && (
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-slate-300 mb-2">Repository (owner/repo)</label>
            <input
              type="text"
              value={configData.github_repo || ''}
              onChange={(e) => setConfigData({ ...configData, github_repo: e.target.value })}
              placeholder="facebook/react"
              className="w-full px-4 py-3 rounded-xl bg-slate-800/50 border border-slate-700/50 text-white placeholder-slate-500 focus:outline-none focus:border-blue-500"
            />
          </div>
          <label className="flex items-center gap-3 cursor-pointer">
            <input
              type="checkbox"
              checked={configData.include_code || false}
              onChange={(e) => setConfigData({ ...configData, include_code: e.target.checked })}
              className="w-5 h-5 rounded bg-slate-800 border-slate-700 text-blue-500 focus:ring-blue-500"
            />
            <span className="text-slate-300">Include code files</span>
          </label>
        </div>
      )}

      {projectData.sourceType === 'pdf' && (
        <div>
          <label className="block text-sm font-medium text-slate-300 mb-2">PDF File Path</label>
          <input
            type="text"
            value={configData.pdf_path || ''}
            onChange={(e) => setConfigData({ ...configData, pdf_path: e.target.value })}
            placeholder="/path/to/document.pdf"
            className="w-full px-4 py-3 rounded-xl bg-slate-800/50 border border-slate-700/50 text-white placeholder-slate-500 focus:outline-none focus:border-blue-500"
          />
        </div>
      )}

      <div className="flex gap-4">
        <button
          onClick={() => setCurrentStep('source')}
          className="flex-1 py-4 rounded-xl bg-slate-800 text-white font-semibold hover:bg-slate-700 transition-colors"
        >
          Back
        </button>
        <button
          onClick={handleStartWorkflow}
          className="flex-1 py-4 rounded-xl bg-gradient-to-r from-blue-500 to-purple-500 text-white font-semibold hover:from-blue-600 hover:to-purple-600 transition-all duration-200"
        >
          Start Workflow
        </button>
      </div>
    </div>
  );

  const renderProgress = () => (
    <div className="space-y-6">
      <div>
        <h2 className="text-3xl font-bold text-white mb-2">
          {currentStep === 'scrape' && 'Scraping Content'}
          {currentStep === 'enhance' && 'AI Enhancement'}
          {currentStep === 'package' && 'Packaging Skill'}
        </h2>
        <p className="text-slate-400">Please wait while we process your content...</p>
      </div>

      {/* Progress Bar */}
      <div className="space-y-2">
        <div className="flex justify-between text-sm">
          <span className="text-slate-400">Progress</span>
          <span className="text-white font-semibold">{progress}%</span>
        </div>
        <div className="h-3 rounded-full bg-slate-800 overflow-hidden">
          <div
            className="h-full bg-gradient-to-r from-blue-500 to-purple-500 transition-all duration-300"
            style={{ width: `${progress}%` }}
          />
        </div>
      </div>

      {/* Logs */}
      <div className="rounded-xl bg-slate-900/50 border border-slate-700/50 p-4 h-64 overflow-y-auto">
        <div className="space-y-1 font-mono text-sm">
          {logs.map((log, i) => (
            <div key={i} className="text-slate-400">{log}</div>
          ))}
        </div>
      </div>

      {/* AI Output */}
      {currentStep === 'enhance' && aiOutput && (
        <div className="rounded-xl bg-slate-900/50 border border-slate-700/50 p-4 h-64 overflow-y-auto">
          <h3 className="text-white font-semibold mb-2">AI Generated Content</h3>
          <div className="text-slate-300 text-sm whitespace-pre-wrap">{aiOutput}</div>
        </div>
      )}

      {/* Error */}
      {error && (
        <div className="rounded-xl bg-red-500/10 border border-red-500/30 p-4 flex items-start gap-3">
          <AlertCircle className="w-5 h-5 text-red-400 flex-shrink-0 mt-0.5" />
          <div>
            <p className="text-red-400 font-semibold">Error</p>
            <p className="text-red-300 text-sm">{error}</p>
          </div>
        </div>
      )}
    </div>
  );

  const renderComplete = () => (
    <div className="text-center space-y-6">
      <div className="w-24 h-24 rounded-full bg-gradient-to-br from-green-500 to-emerald-500 flex items-center justify-center mx-auto">
        <CheckCircle className="w-12 h-12 text-white" />
      </div>
      <div>
        <h2 className="text-3xl font-bold text-white mb-2">Skill Created Successfully!</h2>
        <p className="text-slate-400">Your skill has been created and is ready to use</p>
      </div>
      <div className="flex gap-4 justify-center">
        <button
          onClick={() => window.location.href = `/skills/${skillId}`}
          className="px-6 py-3 rounded-xl bg-gradient-to-r from-blue-500 to-purple-500 text-white font-semibold hover:from-blue-600 hover:to-purple-600 transition-all duration-200"
        >
          View Skill
        </button>
        <button
          onClick={() => window.location.reload()}
          className="px-6 py-3 rounded-xl bg-slate-800 text-white font-semibold hover:bg-slate-700 transition-colors"
        >
          Create Another
        </button>
      </div>
    </div>
  );

  return (
    <div className="p-8">
      {/* Step Indicator */}
      <div className="mb-12">
        <div className="flex items-center justify-between max-w-4xl mx-auto">
          {steps.map((step, index) => {
            const Icon = step.icon;
            const isActive = step.id === currentStep;
            const isCompleted = steps.findIndex(s => s.id === currentStep) > index;

            return (
              <div key={step.id} className="flex items-center">
                <div className="flex flex-col items-center">
                  <div
                    className={`
                      w-12 h-12 rounded-full flex items-center justify-center transition-all duration-200
                      ${isActive ? 'bg-gradient-to-br from-blue-500 to-purple-500 scale-110' :
                        isCompleted ? 'bg-green-500' :
                        'bg-slate-800 border border-slate-700'}
                    `}
                  >
                    <Icon className={`w-6 h-6 ${isActive || isCompleted ? 'text-white' : 'text-slate-500'}`} />
                  </div>
                  <span className={`text-xs mt-2 ${isActive ? 'text-white font-semibold' : 'text-slate-500'}`}>
                    {step.label}
                  </span>
                </div>
                {index < steps.length - 1 && (
                  <div className={`w-16 h-0.5 mx-2 ${isCompleted ? 'bg-green-500' : 'bg-slate-700'}`} />
                )}
              </div>
            );
          })}
        </div>
      </div>

      {/* Content */}
      <div className="max-w-4xl mx-auto">
        <div className="rounded-2xl bg-gradient-to-br from-slate-800/50 to-slate-900/50 border border-slate-700/50 backdrop-blur-xl p-8">
          {currentStep === 'source' && renderSourceSelection()}
          {currentStep === 'configure' && renderConfiguration()}
          {(currentStep === 'scrape' || currentStep === 'enhance' || currentStep === 'package') && renderProgress()}
          {currentStep === 'complete' && renderComplete()}
        </div>
      </div>
    </div>
  );
}
