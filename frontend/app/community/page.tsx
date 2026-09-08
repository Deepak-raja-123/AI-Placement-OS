'use client';

import React, { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { Sidebar } from '@/components/layout/Sidebar';
import { Navbar } from '@/components/layout/Navbar';
import { Users, ThumbsUp, MessageCircle, Plus, Loader2, AlertCircle, X } from 'lucide-react';
import { getCommunityFeed, createPost, CommunityPost } from '@/services/community';
import { isAuthenticated } from '@/services/auth';

export default function CommunityPage() {
  const router = useRouter();
  const [posts, setPosts] = useState<CommunityPost[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showForm, setShowForm] = useState(false);
  const [title, setTitle] = useState('');
  const [content, setContent] = useState('');
  const [tags, setTags] = useState('');
  const [posting, setPosting] = useState(false);
  const [postError, setPostError] = useState<string | null>(null);

  useEffect(() => {
    if (!isAuthenticated()) { router.push('/login'); return; }
    getCommunityFeed()
      .then((res) => setPosts(res.posts))
      .catch((err) => {
        const msg = err instanceof Error ? err.message : 'Failed to load feed.';
        if (msg.includes('401')) { router.push('/login'); return; }
        setError(msg);
      })
      .finally(() => setLoading(false));
  }, [router]);

  const handlePost = async () => {
    if (!title.trim() || !content.trim()) {
      setPostError('Title and content are required.');
      return;
    }
    setPosting(true); setPostError(null);
    try {
      await createPost({
        title,
        content,
        tags: tags.split(',').map((t) => t.trim()).filter(Boolean),
      });
      setTitle(''); setContent(''); setTags('');
      setShowForm(false);
      // Refresh feed
      const res = await getCommunityFeed();
      setPosts(res.posts);
    } catch (err) {
      const msg = err instanceof Error ? err.message : 'Failed to create post.';
      if (msg.includes('401')) { router.push('/login'); return; }
      setPostError(msg);
    } finally { setPosting(false); }
  };

  return (
    <div className="flex min-h-screen bg-slate-950">
      <Sidebar />
      <div className="flex-1 flex flex-col min-w-0">
        <Navbar />
        <main className="p-6 space-y-6 max-w-3xl mx-auto w-full">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-2xl font-bold text-white flex items-center gap-2">
                <Users className="w-6 h-6 text-cyan-400" />
                Community
              </h2>
              <p className="text-sm text-slate-400 mt-1">
                <span className="text-amber-400">Note: Backend returns mock feed — real posts require DB implementation.</span>
              </p>
            </div>
            <button
              onClick={() => setShowForm((v) => !v)}
              className="flex items-center gap-2 gradient-button px-4 py-2 rounded-xl text-white text-sm font-semibold"
            >
              {showForm ? <X className="w-4 h-4" /> : <Plus className="w-4 h-4" />}
              {showForm ? 'Cancel' : 'New Post'}
            </button>
          </div>

          {/* Create Post Form */}
          {showForm && (
            <div className="glass-card p-5 rounded-2xl border border-indigo-500/30 space-y-3">
              <h3 className="text-sm font-semibold text-slate-300">Create a Post</h3>
              <input type="text" value={title} onChange={(e) => setTitle(e.target.value)}
                placeholder="Post title"
                className="w-full bg-slate-900 border border-slate-800 rounded-xl px-4 py-2.5 text-sm text-slate-200 focus:outline-none focus:border-indigo-500" />
              <textarea value={content} onChange={(e) => setContent(e.target.value)}
                placeholder="Share your experience, tips, or questions..."
                rows={4}
                className="w-full bg-slate-900 border border-slate-800 rounded-xl px-4 py-3 text-sm text-slate-200 resize-none focus:outline-none focus:border-indigo-500" />
              <input type="text" value={tags} onChange={(e) => setTags(e.target.value)}
                placeholder="Tags (comma separated, e.g. Zoho, DSA, Interview)"
                className="w-full bg-slate-900 border border-slate-800 rounded-xl px-4 py-2.5 text-sm text-slate-200 focus:outline-none focus:border-indigo-500" />
              {postError && <p className="text-xs text-red-400">{postError}</p>}
              <button onClick={handlePost} disabled={posting}
                className="gradient-button px-5 py-2.5 rounded-xl text-white text-sm font-semibold flex items-center gap-2 disabled:opacity-50">
                {posting ? <Loader2 className="w-4 h-4 animate-spin" /> : <Plus className="w-4 h-4" />}
                Publish Post
              </button>
            </div>
          )}

          {loading && (
            <div className="flex items-center gap-3 text-slate-400">
              <Loader2 className="w-5 h-5 animate-spin text-indigo-500" />
              <span className="text-sm">Loading community feed...</span>
            </div>
          )}

          {error && (
            <div className="flex items-start gap-2 px-4 py-3 rounded-xl border border-red-500/30 bg-red-500/10 text-sm text-red-400">
              <AlertCircle className="w-4 h-4 shrink-0 mt-0.5" />{error}
            </div>
          )}

          {!loading && !error && posts.length === 0 && (
            <div className="glass-card p-10 rounded-2xl border border-slate-800 text-center">
              <Users className="w-10 h-10 text-slate-600 mx-auto mb-3" />
              <p className="text-slate-400 text-sm">No posts yet. Be the first to share!</p>
            </div>
          )}

          <div className="space-y-4">
            {posts.map((post) => (
              <div key={post.id} className="glass-card p-5 rounded-2xl border border-slate-800 hover:border-indigo-500/30 transition space-y-3">
                <div>
                  <h3 className="text-sm font-bold text-slate-200">{post.title}</h3>
                  <p className="text-xs text-indigo-400 mt-0.5">by {post.author}</p>
                </div>
                <div className="flex items-center gap-4 text-xs text-slate-400">
                  <span className="flex items-center gap-1"><ThumbsUp className="w-3.5 h-3.5" />{post.upvotes} upvotes</span>
                  <span className="flex items-center gap-1"><MessageCircle className="w-3.5 h-3.5" />{post.comments_count} comments</span>
                </div>
              </div>
            ))}
          </div>
        </main>
      </div>
    </div>
  );
}
