"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";

type SourceType = "documentation" | "github" | "pdf" | "unified";
type EnhancementMode = "AUTO" | "API" | "LOCAL" | "NONE";

const apiBaseUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

type WorkflowStep = "project" | "source" | "scraping" | "enhancement" | "complete";

export default function CreateSkillPage() {
  const router = useRouter();
  const [currentStep, setCurrentStep] = useState<WorkflowStep>("project");
  const [loading, setLoading] = useState(false);

  // Project data
  const [projectName, setProjectName] = useState("");
  const [projectDescription, setProjectDescription] = useState("");
  const [projectId, setProjectId] = useState<string | null>(null);

  // Source configuration
  const [sourceType, setSourceType] = useState<SourceType>("documentation");
  const [baseUrl, setBaseUrl] = useState("");
  const [githubRepo, setGithubRepo] = useState("");
  const [pdfPath, setPdfPath] = useState("");

  // Job IDs
  const [scrapingJobId, setScrapingJobId] = useState<string | null>(null);
  const [enhancementJobId, setEnhancementJobId] = useState<string | null>(null);
  const [skillId, setSkillId] = useState<string | null>(null);

  // Progress tracking
  const [scrapingProgress, setScrapingProgress] = useState(0);
  const [enhancementProgress, setEnhancementProgress] = useState(0);
  const [statusMessage, setStatusMessage] = useState("");
  const [aiOutput, setAiOutput] = useState("");

  const handleCreateProject = async () => {
    if (!projectName.trim()) {
      alert("Please enter a project name");
      return;
    }

    setLoading(true);
    try {
      const response = await fetch(`${apiBaseUrl}/api/v1/projects`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          name: projectName,
          description: projectDescription || null,
        }),
      });

      if (!response.ok) {
        throw new Error("Failed to create project");
      }

      const project = await response.json();
      setProjectId(project.id);
      setCurrentStep("source");
    } catch (error) {
      alert(error instanceof Error ? error.message : "Failed to create project");
    } finally {
      setLoading(false);
    }
  };

  const handleStartScraping = async () => {
    if (!projectId) return;

    setLoading(true);
    setCurrentStep("scraping");

    try {
      // Create scraping job
      const response = await fetch(`${apiBaseUrl}/api/v1/workflow/scrape/start`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          project_id: projectId,
          source_type: sourceType,
          config_json: {
            base_url: baseUrl,
            github_repo: githubRepo,
            pdf_path: pdfPath,
          },
        }),
      });

      if (!response.ok) {
        throw new Error("Failed to start scraping");
      }

      const job = await response.json();
      setScrapingJobId(job.id);

      // Execute scraping with SSE
      const executeResponse = await fetch(
        `${apiBaseUrl}/api/v1/workflow/scrape/${job.id}/execute`,
        {
          method: "POST",
          headers: { Accept: "text/event-stream" },
        }
      );

      if (!executeResponse.ok || !executeResponse.body) {
        throw new Error("Failed to execute scraping");
      }

      const reader = executeResponse.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "";

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const parts = buffer.split("\n\n");
        buffer = parts.pop() ?? "";

        for (const part of parts) {
          const lines = part.split("\n").filter(Boolean);
          let eventType = "message";
          let dataLine = "";

          for (const line of lines) {
            if (line.startsWith("event:")) {
              eventType = line.slice(6).trim();
            }
            if (line.startsWith("data:")) {
              dataLine += line.slice(5).trim();
            }
          }

          if (!dataLine) continue;

          const payload = JSON.parse(dataLine);

          if (eventType === "progress") {
            setScrapingProgress(payload.progress || 0);
            setStatusMessage(payload.message || "");
          } else if (eventType === "done") {
            if (payload.status === "completed") {
              setCurrentStep("enhancement");
            } else {
              throw new Error("Scraping failed");
            }
          } else if (eventType === "error") {
            throw new Error(payload.message || "Unknown error");
          }
        }
      }
    } catch (error) {
      alert(error instanceof Error ? error.message : "Scraping failed");
      setCurrentStep("source");
    } finally {
      setLoading(false);
    }
  };

  const handleStartEnhancement = async (mode: EnhancementMode) => {
    if (!projectId || !scrapingJobId) return;

    setLoading(true);

    try {
      // Create enhancement job
      const response = await fetch(`${apiBaseUrl}/api/v1/workflow/enhance/start`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          project_id: projectId,
          scraping_job_id: scrapingJobId,
          enhancement_mode: mode,
        }),
      });

      if (!response.ok) {
        throw new Error("Failed to start enhancement");
      }

      const job = await response.json();
      setEnhancementJobId(job.id);

      // Execute enhancement with SSE
      const executeResponse = await fetch(
        `${apiBaseUrl}/api/v1/workflow/enhance/${job.id}/execute`,
        {
          method: "POST",
          headers: { Accept: "text/event-stream" },
        }
      );

      if (!executeResponse.ok || !executeResponse.body) {
        throw new Error("Failed to execute enhancement");
      }

      const reader = executeResponse.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "";

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const parts = buffer.split("\n\n");
        buffer = parts.pop() ?? "";

        for (const part of parts) {
          const lines = part.split("\n").filter(Boolean);
          let eventType = "message";
          let dataLine = "";

          for (const line of lines) {
            if (line.startsWith("event:")) {
              eventType = line.slice(6).trim();
            }
            if (line.startsWith("data:")) {
              dataLine += line.slice(5).trim();
            }
          }

          if (!dataLine) continue;

          const payload = JSON.parse(dataLine);

          if (eventType === "progress") {
            setEnhancementProgress(payload.progress || 0);
            setStatusMessage(payload.message || "");
          } else if (eventType === "ai_chunk") {
            setAiOutput((prev) => prev + (payload.content || ""));
          } else if (eventType === "done") {
            if (payload.status === "completed") {
              setSkillId(payload.skill_id);
              setCurrentStep("complete");
            } else {
              throw new Error("Enhancement failed");
            }
          } else if (eventType === "error") {
            throw new Error(payload.message || "Unknown error");
          }
        }
      }
    } catch (error) {
      alert(error instanceof Error ? error.message : "Enhancement failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="flex flex-col min-h-screen bg-background text-foreground font-mono">
      {/* Header */}
      <header className="h-20 flex items-center justify-between px-6 md:px-12 border-b border-white/5 bg-background/90 backdrop-blur-xl sticky top-0 z-50">
        <Link href="/" className="flex items-center gap-4 hover:opacity-80 transition-opacity">
          <div className="w-12 h-12 bg-primary flex items-center justify-center text-white font-bold text-lg shadow-[0_0_20px_rgba(59,130,246,0.5)]">
            SK
          </div>
          <div className="flex flex-col">
            <h1 className="font-bold text-base tracking-wider uppercase text-slate-100">
              Skills Creator
            </h1>
            <span className="text-[10px] text-slate-500 tracking-widest uppercase">
              Create New Skill
            </span>
          </div>
        </Link>
      </header>

      {/* Progress Steps */}
      <div className="border-b border-white/5 bg-secondary/50">
        <div className="max-w-4xl mx-auto px-6 md:px-12 py-6">
          <div className="flex items-center justify-between">
            {(["project", "source", "scraping", "enhancement", "complete"] as const).map(
              (step, index) => (
                <div key={step} className="flex items-center">
                  <div
                    className={`flex items-center justify-center w-10 h-10 border-2 transition-colors ${
                      currentStep === step
                        ? "border-primary bg-primary text-white"
                        : index <
                          ["project", "source", "scraping", "enhancement", "complete"].indexOf(
                            currentStep
                          )
                        ? "border-emerald-500 bg-emerald-500/20 text-emerald-400"
                        : "border-slate-600 bg-black/20 text-slate-600"
                    }`}
                  >
                    <span className="text-xs font-bold">{index + 1}</span>
                  </div>
                  {index < 4 && (
                    <div
                      className={`w-12 md:w-24 h-0.5 mx-2 ${
                        index <
                        ["project", "source", "scraping", "enhancement", "complete"].indexOf(
                          currentStep
                        )
                          ? "bg-emerald-500"
                          : "bg-slate-700"
                      }`}
                    />
                  )}
                </div>
              )
            )}
          </div>
          <div className="flex justify-between mt-3">
            {["Project", "Source", "Scraping", "Enhancement", "Complete"].map((label) => (
              <span key={label} className="text-[10px] uppercase tracking-wider text-slate-500">
                {label}
              </span>
            ))}
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="flex-1 max-w-4xl mx-auto w-full px-6 md:px-12 py-12">
        {currentStep === "project" && (
          <div className="space-y-6">
            <div>
              <h2 className="text-xl font-bold text-slate-100 mb-2">Create Project</h2>
              <p className="text-sm text-slate-400">
                Start by creating a project to organize your skill
              </p>
            </div>

            <div className="bg-secondary border border-white/5 p-8 space-y-6">
              <div>
                <label className="block text-xs font-bold uppercase tracking-wider text-slate-400 mb-2">
                  Project Name *
                </label>
                <input
                  type="text"
                  value={projectName}
                  onChange={(e) => setProjectName(e.target.value)}
                  placeholder="e.g., FastAPI Documentation"
                  className="w-full px-4 py-3 bg-black/20 border border-slate-700 text-slate-200 placeholder-slate-600 text-sm focus:outline-none focus:border-primary focus:ring-2 focus:ring-primary/60"
                />
              </div>

              <div>
                <label className="block text-xs font-bold uppercase tracking-wider text-slate-400 mb-2">
                  Description (Optional)
                </label>
                <textarea
                  value={projectDescription}
                  onChange={(e) => setProjectDescription(e.target.value)}
                  placeholder="Describe what this skill will do..."
                  rows={4}
                  className="w-full px-4 py-3 bg-black/20 border border-slate-700 text-slate-200 placeholder-slate-600 text-sm focus:outline-none focus:border-primary focus:ring-2 focus:ring-primary/60"
                />
              </div>

              <button
                onClick={handleCreateProject}
                disabled={loading || !projectName.trim()}
                className="w-full px-6 py-4 bg-primary hover:bg-primary-hover text-white text-sm font-bold uppercase tracking-wider transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {loading ? "Creating..." : "Create Project & Continue"}
              </button>
            </div>
          </div>
        )}

        {currentStep === "source" && (
          <div className="space-y-6">
            <div>
              <h2 className="text-xl font-bold text-slate-100 mb-2">Configure Source</h2>
              <p className="text-sm text-slate-400">
                Choose where to scrape content from
              </p>
            </div>

            <div className="bg-secondary border border-white/5 p-8 space-y-6">
              <div>
                <label className="block text-xs font-bold uppercase tracking-wider text-slate-400 mb-3">
                  Source Type
                </label>
                <div className="grid grid-cols-2 gap-4">
                  {(["documentation", "github", "pdf", "unified"] as const).map((type) => (
                    <button
                      key={type}
                      onClick={() => setSourceType(type)}
                      className={`p-4 border-2 text-left transition-colors ${
                        sourceType === type
                          ? "border-primary bg-primary/10"
                          : "border-slate-700 hover:border-slate-600"
                      }`}
                    >
                      <div className="text-sm font-bold text-slate-200 uppercase">
                        {type}
                      </div>
                    </button>
                  ))}
                </div>
              </div>

              {sourceType === "documentation" && (
                <div>
                  <label className="block text-xs font-bold uppercase tracking-wider text-slate-400 mb-2">
                    Documentation URL
                  </label>
                  <input
                    type="url"
                    value={baseUrl}
                    onChange={(e) => setBaseUrl(e.target.value)}
                    placeholder="https://docs.example.com"
                    className="w-full px-4 py-3 bg-black/20 border border-slate-700 text-slate-200 placeholder-slate-600 text-sm focus:outline-none focus:border-primary"
                  />
                </div>
              )}

              {sourceType === "github" && (
                <div>
                  <label className="block text-xs font-bold uppercase tracking-wider text-slate-400 mb-2">
                    GitHub Repository
                  </label>
                  <input
                    type="text"
                    value={githubRepo}
                    onChange={(e) => setGithubRepo(e.target.value)}
                    placeholder="owner/repo"
                    className="w-full px-4 py-3 bg-black/20 border border-slate-700 text-slate-200 placeholder-slate-600 text-sm focus:outline-none focus:border-primary"
                  />
                </div>
              )}

              {sourceType === "pdf" && (
                <div>
                  <label className="block text-xs font-bold uppercase tracking-wider text-slate-400 mb-2">
                    PDF File Path
                  </label>
                  <input
                    type="text"
                    value={pdfPath}
                    onChange={(e) => setPdfPath(e.target.value)}
                    placeholder="/path/to/document.pdf"
                    className="w-full px-4 py-3 bg-black/20 border border-slate-700 text-slate-200 placeholder-slate-600 text-sm focus:outline-none focus:border-primary"
                  />
                </div>
              )}

              <button
                onClick={handleStartScraping}
                disabled={loading}
                className="w-full px-6 py-4 bg-primary hover:bg-primary-hover text-white text-sm font-bold uppercase tracking-wider transition-colors disabled:opacity-50"
              >
                {loading ? "Starting..." : "Start Scraping"}
              </button>
            </div>
          </div>
        )}

        {currentStep === "scraping" && (
          <div className="space-y-6">
            <div>
              <h2 className="text-xl font-bold text-slate-100 mb-2">Scraping Content</h2>
              <p className="text-sm text-slate-400">
                Extracting content from {sourceType}...
              </p>
            </div>

            <div className="bg-secondary border border-white/5 p-8 space-y-6">
              <div className="space-y-3">
                <div className="flex justify-between text-sm">
                  <span className="text-slate-400">{statusMessage}</span>
                  <span className="text-primary font-bold">{scrapingProgress}%</span>
                </div>
                <div className="w-full h-3 bg-black/40 border border-white/10 overflow-hidden">
                  <div
                    className="h-full bg-primary transition-all duration-300 shadow-[0_0_10px_rgba(59,130,246,0.5)]"
                    style={{ width: `${scrapingProgress}%` }}
                  />
                </div>
              </div>

              <div className="flex items-center justify-center py-8">
                <div className="flex items-center gap-2">
                  <div className="w-3 h-3 bg-primary animate-bounce [animation-delay:-0.3s]" />
                  <div className="w-3 h-3 bg-primary animate-bounce [animation-delay:-0.15s]" />
                  <div className="w-3 h-3 bg-primary animate-bounce" />
                </div>
              </div>
            </div>
          </div>
        )}

        {currentStep === "enhancement" && (
          <div className="space-y-6">
            <div>
              <h2 className="text-xl font-bold text-slate-100 mb-2">AI Enhancement</h2>
              <p className="text-sm text-slate-400">
                Choose how to enhance the scraped content with AI
              </p>
            </div>

            {!loading ? (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {(["AUTO", "API", "LOCAL", "NONE"] as const).map((mode) => (
                  <button
                    key={mode}
                    onClick={() => handleStartEnhancement(mode)}
                    className="bg-secondary border border-white/5 p-6 hover:border-primary/30 transition-colors text-left"
                  >
                    <div className="text-base font-bold text-slate-100 mb-2">{mode}</div>
                    <div className="text-xs text-slate-400">
                      {mode === "AUTO" && "Automatically choose best method"}
                      {mode === "API" && "Use Claude API for enhancement"}
                      {mode === "LOCAL" && "Use local model"}
                      {mode === "NONE" && "Skip AI enhancement"}
                    </div>
                  </button>
                ))}
              </div>
            ) : (
              <div className="bg-secondary border border-white/5 p-8 space-y-6">
                <div className="space-y-3">
                  <div className="flex justify-between text-sm">
                    <span className="text-slate-400">{statusMessage}</span>
                    <span className="text-primary font-bold">{enhancementProgress}%</span>
                  </div>
                  <div className="w-full h-3 bg-black/40 border border-white/10 overflow-hidden">
                    <div
                      className="h-full bg-primary transition-all duration-300"
                      style={{ width: `${enhancementProgress}%` }}
                    />
                  </div>
                </div>

                {aiOutput && (
                  <div className="bg-black/40 border border-white/10 p-4 max-h-96 overflow-y-auto">
                    <pre className="text-xs text-slate-300 whitespace-pre-wrap font-mono">
                      {aiOutput}
                    </pre>
                  </div>
                )}
              </div>
            )}
          </div>
        )}

        {currentStep === "complete" && (
          <div className="space-y-6">
            <div className="text-center py-12">
              <div className="w-20 h-20 bg-emerald-500/20 border-2 border-emerald-500 mx-auto mb-6 flex items-center justify-center">
                <svg
                  className="w-10 h-10 text-emerald-400"
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke="currentColor"
                >
                  <path
                    strokeLinecap="square"
                    strokeLinejoin="miter"
                    strokeWidth={2}
                    d="M5 13l4 4L19 7"
                  />
                </svg>
              </div>
              <h2 className="text-2xl font-bold text-slate-100 mb-2">Skill Created!</h2>
              <p className="text-sm text-slate-400 mb-8">
                Your skill has been successfully generated
              </p>

              <div className="flex gap-4 justify-center">
                <Link
                  href="/"
                  className="px-6 py-3 bg-secondary border border-white/5 hover:border-primary/30 text-white text-sm font-bold uppercase tracking-wider transition-colors"
                >
                  Back to Dashboard
                </Link>
                <Link
                  href={`/skills/${skillId}`}
                  className="px-6 py-3 bg-primary hover:bg-primary-hover text-white text-sm font-bold uppercase tracking-wider transition-colors"
                >
                  View Skill
                </Link>
              </div>
            </div>
          </div>
        )}
      </div>
    </main>
  );
}
