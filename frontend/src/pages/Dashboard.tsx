import { useEffect, useState } from 'react';
import { Activity, TrendingUp, Package, Clock, ArrowRight } from 'lucide-react';
import { Link } from 'react-router-dom';

interface Stats {
  totalProjects: number;
  totalSkills: number;
  activeJobs: number;
  completedToday: number;
}

interface RecentActivity {
  id: string;
  action: string;
  project: string;
  timestamp: string;
  status: 'completed' | 'running' | 'failed';
}

export default function Dashboard() {
  const [stats, setStats] = useState<Stats>({
    totalProjects: 0,
    totalSkills: 0,
    activeJobs: 0,
    completedToday: 0,
  });
  const [activities, setActivities] = useState<RecentActivity[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      // Fetch projects
      const projectsRes = await fetch('http://localhost:8000/api/v1/projects');
      const projects = await projectsRes.json();

      // Fetch skills
      const skillsRes = await fetch('http://localhost:8000/api/v1/skills');
      const skills = await skillsRes.json();

      setStats({
        totalProjects: projects.length,
        totalSkills: skills.length,
        activeJobs: 0,
        completedToday: 0,
      });

      setLoading(false);
    } catch (error) {
      console.error('Failed to fetch dashboard data:', error);
      setLoading(false);
    }
  };

  const statCards = [
    {
      title: 'Total Projects',
      value: stats.totalProjects,
      icon: Package,
      color: 'from-blue-500 to-cyan-500',
      bgColor: 'from-blue-500/10 to-cyan-500/10',
    },
    {
      title: 'Skills Created',
      value: stats.totalSkills,
      icon: TrendingUp,
      color: 'from-purple-500 to-pink-500',
      bgColor: 'from-purple-500/10 to-pink-500/10',
    },
    {
      title: 'Active Jobs',
      value: stats.activeJobs,
      icon: Activity,
      color: 'from-green-500 to-emerald-500',
      bgColor: 'from-green-500/10 to-emerald-500/10',
    },
    {
      title: 'Completed Today',
      value: stats.completedToday,
      icon: Clock,
      color: 'from-orange-500 to-red-500',
      bgColor: 'from-orange-500/10 to-red-500/10',
    },
  ];

  return (
    <div className="p-8">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-4xl font-bold text-white mb-2">Dashboard</h1>
        <p className="text-slate-400">Welcome back! Here's what's happening with your skills.</p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        {statCards.map((stat) => {
          const Icon = stat.icon;
          return (
            <div
              key={stat.title}
              className="relative overflow-hidden rounded-2xl bg-gradient-to-br from-slate-800/50 to-slate-900/50 border border-slate-700/50 backdrop-blur-xl p-6 hover:scale-105 transition-transform duration-200"
            >
              <div className={`absolute top-0 right-0 w-32 h-32 bg-gradient-to-br ${stat.bgColor} blur-3xl opacity-50`} />
              <div className="relative">
                <div className={`w-12 h-12 rounded-xl bg-gradient-to-br ${stat.color} flex items-center justify-center mb-4`}>
                  <Icon className="w-6 h-6 text-white" />
                </div>
                <p className="text-slate-400 text-sm mb-1">{stat.title}</p>
                <p className="text-3xl font-bold text-white">{stat.value}</p>
              </div>
            </div>
          );
        })}
      </div>

      {/* Quick Actions */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
        <Link
          to="/create"
          className="group relative overflow-hidden rounded-2xl bg-gradient-to-br from-blue-500/10 to-purple-500/10 border border-blue-500/30 backdrop-blur-xl p-8 hover:scale-105 transition-all duration-200"
        >
          <div className="absolute top-0 right-0 w-64 h-64 bg-gradient-to-br from-blue-500/20 to-purple-500/20 blur-3xl opacity-50 group-hover:opacity-70 transition-opacity" />
          <div className="relative">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-2xl font-bold text-white">Create New Skill</h3>
              <ArrowRight className="w-6 h-6 text-blue-400 group-hover:translate-x-2 transition-transform" />
            </div>
            <p className="text-slate-400">
              Start a new skill creation workflow from documentation, GitHub, or PDF sources.
            </p>
          </div>
        </Link>

        <Link
          to="/projects"
          className="group relative overflow-hidden rounded-2xl bg-gradient-to-br from-green-500/10 to-emerald-500/10 border border-green-500/30 backdrop-blur-xl p-8 hover:scale-105 transition-all duration-200"
        >
          <div className="absolute top-0 right-0 w-64 h-64 bg-gradient-to-br from-green-500/20 to-emerald-500/20 blur-3xl opacity-50 group-hover:opacity-70 transition-opacity" />
          <div className="relative">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-2xl font-bold text-white">View Projects</h3>
              <ArrowRight className="w-6 h-6 text-green-400 group-hover:translate-x-2 transition-transform" />
            </div>
            <p className="text-slate-400">
              Manage your existing projects and track their progress.
            </p>
          </div>
        </Link>
      </div>

      {/* Recent Activity */}
      <div className="rounded-2xl bg-gradient-to-br from-slate-800/50 to-slate-900/50 border border-slate-700/50 backdrop-blur-xl p-6">
        <h2 className="text-2xl font-bold text-white mb-6">Recent Activity</h2>
        {activities.length === 0 ? (
          <div className="text-center py-12">
            <Activity className="w-12 h-12 text-slate-600 mx-auto mb-4" />
            <p className="text-slate-400">No recent activity</p>
            <p className="text-slate-500 text-sm mt-2">Create your first skill to get started</p>
          </div>
        ) : (
          <div className="space-y-4">
            {activities.map((activity) => (
              <div
                key={activity.id}
                className="flex items-center justify-between p-4 rounded-xl bg-slate-800/50 border border-slate-700/50"
              >
                <div className="flex items-center gap-4">
                  <div className={`w-2 h-2 rounded-full ${
                    activity.status === 'completed' ? 'bg-green-500' :
                    activity.status === 'running' ? 'bg-blue-500 animate-pulse' :
                    'bg-red-500'
                  }`} />
                  <div>
                    <p className="text-white font-medium">{activity.action}</p>
                    <p className="text-slate-400 text-sm">{activity.project}</p>
                  </div>
                </div>
                <p className="text-slate-500 text-sm">{activity.timestamp}</p>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
