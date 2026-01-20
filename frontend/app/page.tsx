"use client";

import { useState, useEffect } from "react";
import Link from "next/link";

type Project = {
  id: string;
  name: string;
  description: string | null;
  created_at: string;
  updated_at: string;
};

type ScrapingJob = {
  id: string;
  project_id: string;
  status: "pending" | "running" | "completed" | "failed" | "cancelled";
  source_type: "documentation" | "github" | "pdf" | "unified";
  progress: number;
  total_pages: number | null;
  created_at: string;
};

type Skill = {
  id: string;
  project_id: string;
  name: string;
  description: string | null;
  target_platform: "claude" | "gemini" | "openai" | "markdown";
  created_at: string;
};

const apiBaseUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

const StatusBadge = ({ status }: { status: string }) => {
  const colors = {
    pending: "bg-amber-500/20 text-amber-400 border-amber-500/30",
    running: "bg-blue-500/20 text-blue-400 border-blue-500/30",
    completed: "bg-emerald-500/20 text-emerald-400 border-emerald-500/30",
    failed: "bg-red-500/20 text-red-400 border-red-500/30",
    cancelled: "bg-slate-500/20 text-slate-400 border-slate-500/30",
  };

  return (
    <span
      className={`px-2 py-1 text-[10px] uppercase tracking-widest font-bold border ${
        colors[status as keyof typeof colors] || colors.pending
      }`}
    >
      {status}
    </span>
  );
};

const ProgressBar = ({ progress }: { progress: number }) => (
  <div className="w-full h-2 bg-black/40 border border-white/10 overflow-hidden">
    <div
      className="h-full bg-primary transition-all duration-300 shadow-[0_0_10px_rgba(59,130,246,0.5)]"
      style={{ width: `${progress}%` }}
    />
  </div>
);

export default function Home() {
  const [projects, setProjects] = useState<Project[]>([]);
  const [recentJobs, setRecentJobs] = useState<ScrapingJob[]>([]);
  const [recentSkills, setRecentSkills] = useState<Skill[]>([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<"overview" | "projects" | "jobs" | "skills">("overview");

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [projectsRes, jobsRes, skillsRes] = await Promise.all([
        fetch(`${apiBaseUrl}/api/v1/projects?page=1&page_size=10`),
        fetch(`${apiBaseUrl}/api/v1/scraping-jobs?page=1&page_size=5`),
        fetch(`${apiBaseUrl}/api/v1/skills?page=1&page_size=5`),
      ]);

      if (projectsRes.ok) {
        const data = await projectsRes.json();
        setProjects(data.items || []);
      }
      if (jobsRes.ok) {
        const data = await jobsRes.json();
        setRecentJobs(data.items || []);
      }
      if (skillsRes.ok) {
        const data = await skillsRes.json();
        setRecentSkills(data.items || []);
      }
    } catch (error) {
      console.error("Failed to fetch data:", error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="flex flex-col min-h-screen bg-background text-foreground font-mono selection:bg-primary/30 selection:text-white">
      {/* Header */}
      <header className="h-20 flex items-center justify-between px-6 md:px-12 border-b border-white/5 bg-background/90 backdrop-blur-xl sticky top-0 z-50">
        <div className="flex items-center gap-4">
          <div className="w-12 h-12 bg-primary flex items-center justify-center text-white font-bold text-lg shadow-[0_0_20px_rgba(59,130,246,0.5)]">
            SK
          </div>
          <div className="flex flex-col">
            <h1 className="font-bold text-base tracking-wider uppercase text-slate-100">
              Skills Creator
            </h1>
            <span className="text-[10px] text-slate-500 tracking-widest uppercase">
              AI-Powered Skill Generation
            </span>
          </div>
        </div>

        <div className="flex items-center gap-4">
          <div className="hidden sm:flex items-center gap-2 px-3 py-1.5 bg-secondary border border-white/5">
            <div className="w-1.5 h-1.5 rounded-full bg-emerald-500 shadow-[0_0_8px_rgba(16,185,129,0.6)] animate-pulse" />
            <span className="text-[10px] font-bold tracking-wider text-slate-400 uppercase">
              System Online
            </span>
          </div>
          <Link
            href="/create"
            className="px-4 py-2 bg-primary hover:bg-primary-hover text-white text-xs font-bold uppercase tracking-wider transition-colors shadow-[0_0_15px_rgba(59,130,246,0.3)]"
          >
            + New Skill
          </Link>
        </div>
      </header>

      {/* Navigation Tabs */}
      <nav className="border-b border-white/5 bg-secondary/50">
        <div className="max-w-7xl mx-auto px-6 md:px-12">
          <div className="flex gap-1">
            {(["overview", "projects", "jobs", "skills"] as const).map((tab) => (
              <button
                key={tab}
                onClick={() => setActiveTab(tab)}
                className={`px-6 py-4 text-xs font-bold uppercase tracking-widest transition-colors border-b-2 ${
                  activeTab === tab
                    ? "border-primary text-primary"
                    : "border-transparent text-slate-500 hover:text-slate-300"
                }`}
              >
                {tab}
              </button>
            ))}
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <div className="flex-1 max-w-7xl mx-auto w-full px-6 md:px-12 py-12">
        {loading ? (
          <div className="flex items-center justify-center h-64">
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 bg-primary animate-bounce [animation-delay:-0.3s]" />
              <div className="w-3 h-3 bg-primary animate-bounce [animation-delay:-0.15s]" />
              <div className="w-3 h-3 bg-primary animate-bounce" />
            </div>
          </div>
        ) : (
          <>
            {activeTab === "overview" && (
              <div className="space-y-8">
                {/* Stats Grid */}
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                  <div className="bg-secondary border border-white/5 p-6 shadow-xl">
                    <div className="flex items-center justify-between mb-4">
                      <span className="text-[10px] uppercase tracking-widest text-slate-500 font-bold">
                        Total Projects
                      </span>
                      <div className="w-8 h-8 bg-primary/20 border border-primary/30 flex items-center justify-center">
                        <span className="text-primary text-xs font-bold">P</span>
                      </div>
                    </div>
                    <div className="text-4xl font-bold text-slate-100">{projects.length}</div>
                  </div>

                  <div className="bg-secondary border border-white/5 p-6 shadow-xl">
                    <div className="flex items-center justify-between mb-4">
                      <span className="text-[10px] uppercase tracking-widest text-slate-500 font-bold">
                        Active Jobs
                      </span>
                      <div className="w-8 h-8 bg-blue-500/20 border border-blue-500/30 flex items-center justify-center">
                        <span className="text-blue-400 text-xs font-bold">J</span>
                      </div>
                    </div>
                    <div className="text-4xl font-bold text-slate-100">
                      {recentJobs.filter((j) => j.status === "running").length}
                    </div>
                  </div>

                  <div className="bg-secondary border border-white/5 p-6 shadow-xl">
                    <div className="flex items-center justify-between mb-4">
                      <span className="text-[10px] uppercase tracking-widest text-slate-500 font-bold">
                        Generated Skills
                      </span>
                      <div className="w-8 h-8 bg-emerald-500/20 border border-emerald-500/30 flex items-center justify-center">
                        <span className="text-emerald-400 text-xs font-bold">S</span>
                      </div>
                    </div>
                    <div className="text-4xl font-bold text-slate-100">{recentSkills.length}</div>
                  </div>
                </div>

                {/* Recent Activity */}
                <div className="space-y-6">
                  <h2 className="text-sm font-bold uppercase tracking-widest text-slate-300">
                    Recent Activity
                  </h2>

                  {recentJobs.length === 0 ? (
                    <div className="bg-secondary border border-white/5 p-12 text-center">
                      <div className="text-slate-500 text-sm">No recent jobs</div>
                      <Link
                        href="/create"
                        className="inline-block mt-4 px-6 py-3 bg-primary hover:bg-primary-hover text-white text-xs font-bold uppercase tracking-wider transition-colors"
                      >
                        Create Your First Skill
                      </Link>
                    </div>
                  ) : (
                    <div className="space-y-4">
                      {recentJobs.map((job) => (
                        <div
                          key={job.id}
                          className="bg-secondary border border-white/5 p-6 hover:border-primary/30 transition-colors"
                        >
                          <div className="flex items-start justify-between mb-4">
                            <div className="flex-1">
                              <div className="flex items-center gap-3 mb-2">
                                <span className="text-xs font-bold text-slate-200">
                                  {job.source_type.toUpperCase()} Scraping
                                </span>
                                <StatusBadge status={job.status} />
                              </div>
                              <div className="text-[10px] text-slate-500 uppercase tracking-wider">
                                {new Date(job.created_at).toLocaleString()}
                              </div>
                            </div>
                          </div>
                          {job.status === "running" && (
                            <div className="space-y-2">
                              <div className="flex justify-between text-[10px] text-slate-400">
                                <span>Progress</span>
                                <span>{job.progress}%</span>
                              </div>
                              <ProgressBar progress={job.progress} />
                            </div>
                          )}
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            )}

            {activeTab === "projects" && (
              <div className="space-y-6">
                <div className="flex items-center justify-between">
                  <h2 className="text-sm font-bold uppercase tracking-widest text-slate-300">
                    All Projects
                  </h2>
                  <Link
                    href="/projects/new"
                    className="px-4 py-2 bg-primary hover:bg-primary-hover text-white text-xs font-bold uppercase tracking-wider transition-colors"
                  >
                    + New Project
                  </Link>
                </div>

                {projects.length === 0 ? (
                  <div className="bg-secondary border border-white/5 p-12 text-center">
                    <div className="text-slate-500 text-sm">No projects yet</div>
                  </div>
                ) : (
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    {projects.map((project) => (
                      <Link
                        key={project.id}
                        href={`/projects/${project.id}`}
                        className="bg-secondary border border-white/5 p-6 hover:border-primary/30 transition-colors group"
                      >
                        <h3 className="text-base font-bold text-slate-100 mb-2 group-hover:text-primary transition-colors">
                          {project.name}
                        </h3>
                        {project.description && (
                          <p className="text-xs text-slate-400 mb-4">{project.description}</p>
                        )}
                        <div className="text-[10px] text-slate-500 uppercase tracking-wider">
                          Created {new Date(project.created_at).toLocaleDateString()}
                        </div>
                      </Link>
                    ))}
                  </div>
                )}
              </div>
            )}

            {activeTab === "jobs" && (
              <div className="space-y-6">
                <h2 className="text-sm font-bold uppercase tracking-widest text-slate-300">
                  All Jobs
                </h2>
                {recentJobs.length === 0 ? (
                  <div className="bg-secondary border border-white/5 p-12 text-center">
                    <div className="text-slate-500 text-sm">No jobs yet</div>
                  </div>
                ) : (
                  <div className="space-y-4">
                    {recentJobs.map((job) => (
                      <div
                        key={job.id}
                        className="bg-secondary border border-white/5 p-6"
                      >
                        <div className="flex items-start justify-between">
                          <div className="flex-1">
                            <div className="flex items-center gap-3 mb-2">
                              <span className="text-xs font-bold text-slate-200">
                                {job.source_type.toUpperCase()}
                              </span>
                              <StatusBadge status={job.status} />
                            </div>
                            <div className="text-[10px] text-slate-500 uppercase tracking-wider">
                              {new Date(job.created_at).toLocaleString()}
                            </div>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}

            {activeTab === "skills" && (
              <div className="space-y-6">
                <h2 className="text-sm font-bold uppercase tracking-widest text-slate-300">
                  Generated Skills
                </h2>
                {recentSkills.length === 0 ? (
                  <div className="bg-secondary border border-white/5 p-12 text-center">
                    <div className="text-slate-500 text-sm">No skills generated yet</div>
                  </div>
                ) : (
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    {recentSkills.map((skill) => (
                      <div
                        key={skill.id}
                        className="bg-secondary border border-white/5 p-6 hover:border-primary/30 transition-colors"
                      >
                        <div className="flex items-start justify-between mb-4">
                          <h3 className="text-base font-bold text-slate-100">{skill.name}</h3>
                          <span className="px-2 py-1 text-[10px] uppercase tracking-widest font-bold bg-primary/20 text-primary border border-primary/30">
                            {skill.target_platform}
                          </span>
                        </div>
                        {skill.description && (
                          <p className="text-xs text-slate-400 mb-4">{skill.description}</p>
                        )}
                        <div className="text-[10px] text-slate-500 uppercase tracking-wider">
                          Created {new Date(skill.created_at).toLocaleDateString()}
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}
          </>
        )}
      </div>

      {/* Footer */}
      <footer className="border-t border-white/5 bg-secondary/50 py-6">
        <div className="max-w-7xl mx-auto px-6 md:px-12 flex justify-between items-center text-[10px] uppercase tracking-widest text-slate-500 font-bold">
          <span>Skills Creator v1.0.0</span>
          <span>Powered by Claude AI</span>
        </div>
      </footer>
    </main>
  );
}
