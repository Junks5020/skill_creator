import { useEffect, useState } from 'react';
import { Search, Download, Eye, Package, Calendar, Tag } from 'lucide-react';

interface Skill {
  id: string;
  name: string;
  description: string;
  skill_content: string;
  target_platform: string;
  package_path: string | null;
  created_at: string;
  metadata: Record<string, any>;
}

export default function Skills() {
  const [skills, setSkills] = useState<Skill[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedSkill, setSelectedSkill] = useState<Skill | null>(null);

  useEffect(() => {
    fetchSkills();
  }, []);

  const fetchSkills = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/v1/skills');
      const data = await response.json();
      setSkills(data);
      setLoading(false);
    } catch (error) {
      console.error('Failed to fetch skills:', error);
      setLoading(false);
    }
  };

  const downloadSkill = async (skillId: string) => {
    try {
      const response = await fetch(`http://localhost:8000/api/v1/workflow/package/${skillId}/download`);
      const data = await response.json();

      // Create a blob and download
      const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `${data.name}.json`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (error) {
      console.error('Failed to download skill:', error);
    }
  };

  const filteredSkills = skills.filter(skill =>
    skill.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
    skill.description?.toLowerCase().includes(searchQuery.toLowerCase())
  );

  return (
    <div className="p-8">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-4xl font-bold text-white mb-2">Skills</h1>
        <p className="text-slate-400">View and manage your created skills</p>
      </div>

      {/* Search */}
      <div className="mb-6">
        <div className="relative max-w-md">
          <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-slate-400" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search skills..."
            className="w-full pl-12 pr-4 py-3 rounded-xl bg-slate-800/50 border border-slate-700/50 text-white placeholder-slate-500 focus:outline-none focus:border-blue-500 transition-colors"
          />
        </div>
      </div>

      {/* Skills Grid */}
      {loading ? (
        <div className="text-center py-12">
          <div className="w-12 h-12 border-4 border-blue-500 border-t-transparent rounded-full animate-spin mx-auto mb-4" />
          <p className="text-slate-400">Loading skills...</p>
        </div>
      ) : filteredSkills.length === 0 ? (
        <div className="text-center py-12 rounded-2xl bg-slate-800/50 border border-slate-700/50">
          <Package className="w-16 h-16 text-slate-600 mx-auto mb-4" />
          <p className="text-slate-400 mb-2">No skills found</p>
          <p className="text-slate-500 text-sm">
            {searchQuery ? 'Try a different search term' : 'Create your first skill to get started'}
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {filteredSkills.map((skill) => (
            <div
              key={skill.id}
              className="group relative overflow-hidden rounded-2xl bg-gradient-to-br from-slate-800/50 to-slate-900/50 border border-slate-700/50 backdrop-blur-xl p-6 hover:scale-105 transition-all duration-200"
            >
              <div className="absolute top-0 right-0 w-32 h-32 bg-gradient-to-br from-purple-500/10 to-pink-500/10 blur-3xl opacity-0 group-hover:opacity-100 transition-opacity" />

              <div className="relative">
                <div className="flex items-start justify-between mb-4">
                  <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-purple-500 to-pink-500 flex items-center justify-center">
                    <Package className="w-6 h-6 text-white" />
                  </div>
                  <div className="flex gap-2">
                    <button
                      onClick={() => setSelectedSkill(skill)}
                      className="p-2 rounded-lg bg-slate-700/50 hover:bg-slate-600/50 transition-colors"
                      title="View Details"
                    >
                      <Eye className="w-5 h-5 text-slate-300" />
                    </button>
                    <button
                      onClick={() => downloadSkill(skill.id)}
                      className="p-2 rounded-lg bg-slate-700/50 hover:bg-slate-600/50 transition-colors"
                      title="Download"
                    >
                      <Download className="w-5 h-5 text-slate-300" />
                    </button>
                  </div>
                </div>

                <h3 className="text-xl font-bold text-white mb-2">{skill.name}</h3>
                <p className="text-slate-400 text-sm mb-4 line-clamp-2">
                  {skill.description || 'No description'}
                </p>

                <div className="flex items-center gap-4 text-slate-500 text-xs">
                  <div className="flex items-center gap-2">
                    <Tag className="w-4 h-4" />
                    <span className="px-2 py-1 rounded-lg bg-slate-700/50 text-slate-300">
                      {skill.target_platform || 'claude'}
                    </span>
                  </div>
                  <div className="flex items-center gap-2">
                    <Calendar className="w-4 h-4" />
                    <span>{new Date(skill.created_at).toLocaleDateString()}</span>
                  </div>
                </div>

                {skill.metadata && (
                  <div className="mt-4 pt-4 border-t border-slate-700/50">
                    <div className="flex gap-4 text-xs text-slate-400">
                      {skill.metadata.content_count && (
                        <span>{skill.metadata.content_count} sources</span>
                      )}
                      {skill.metadata.total_words && (
                        <span>{skill.metadata.total_words.toLocaleString()} words</span>
                      )}
                      {skill.metadata.enhancement_mode && (
                        <span>Mode: {skill.metadata.enhancement_mode}</span>
                      )}
                    </div>
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Skill Detail Modal */}
      {selectedSkill && (
        <div
          className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center p-8 z-50"
          onClick={() => setSelectedSkill(null)}
        >
          <div
            className="max-w-4xl w-full max-h-[80vh] overflow-y-auto rounded-2xl bg-gradient-to-br from-slate-800 to-slate-900 border border-slate-700 p-8"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-start justify-between mb-6">
              <div>
                <h2 className="text-3xl font-bold text-white mb-2">{selectedSkill.name}</h2>
                <p className="text-slate-400">{selectedSkill.description}</p>
              </div>
              <button
                onClick={() => setSelectedSkill(null)}
                className="p-2 rounded-lg hover:bg-slate-700/50 transition-colors"
              >
                <span className="text-2xl text-slate-400">×</span>
              </button>
            </div>

            <div className="space-y-6">
              <div>
                <h3 className="text-lg font-semibold text-white mb-3">Skill Content</h3>
                <div className="rounded-xl bg-slate-900/50 border border-slate-700/50 p-6 max-h-96 overflow-y-auto">
                  <pre className="text-slate-300 text-sm whitespace-pre-wrap font-mono">
                    {selectedSkill.skill_content || 'No content available'}
                  </pre>
                </div>
              </div>

              <div className="flex gap-4">
                <button
                  onClick={() => downloadSkill(selectedSkill.id)}
                  className="flex-1 flex items-center justify-center gap-2 px-6 py-3 rounded-xl bg-gradient-to-r from-blue-500 to-purple-500 text-white font-semibold hover:from-blue-600 hover:to-purple-600 transition-all duration-200"
                >
                  <Download className="w-5 h-5" />
                  Download Skill
                </button>
                <button
                  onClick={() => setSelectedSkill(null)}
                  className="px-6 py-3 rounded-xl bg-slate-700 text-white font-semibold hover:bg-slate-600 transition-colors"
                >
                  Close
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
