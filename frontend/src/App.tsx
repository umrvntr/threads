import React, { useState, useEffect } from 'react';
import { Send, MessageSquare, Shield, Activity, Terminal, RefreshCw, Sparkles, Monitor, Copy, Check, LogOut, Lock } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

const App = () => {
  const [activeTab, setActiveTab] = useState<'post' | 'comment' | 'monitor'>('post');
  const [postText, setPostText] = useState('');
  const [commentText, setCommentText] = useState('');
  const [postId, setPostId] = useState('');
  const [monitorId, setMonitorId] = useState('');
  const [monitoredComments, setMonitoredComments] = useState<any[]>([]);
  const [feed, setFeed] = useState<any[]>([]);

  const [aiPrompt, setAiPrompt] = useState('');
  const [aiSuggestions, setAiSuggestions] = useState<any[]>([]);
  const [showAi, setShowAi] = useState(false);

  const [status, setStatus] = useState<{ healthy: boolean; bot_status: string; username: string }>({ healthy: false, bot_status: 'disconnected', username: '' });
  const [logs, setLogs] = useState<{ id: string; msg: string; type: 'info' | 'error' | 'success' }[]>([]);
  const [loading, setLoading] = useState(false);

  // Login state
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [isLoggingIn, setIsLoggingIn] = useState(false);
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [loginError, setLoginError] = useState('');

  useEffect(() => {
    checkHealth();
    const interval = setInterval(checkHealth, 30000);
    return () => clearInterval(interval);
  }, []);

  const checkHealth = async () => {
    try {
      const res = await fetch('http://localhost:8000/api/health');
      const data = await res.json();
      setStatus(data);
      // Update login state based on bot status
      setIsLoggedIn(data.bot_status === 'connected' && !!data.username);
    } catch (e) {
      setStatus({ healthy: false, bot_status: 'error', username: '' });
      setIsLoggedIn(false);
    }
  };

  const handleLogin = async () => {
    if (!username || !password) {
      setLoginError('Please enter both username and password');
      return;
    }

    setIsLoggingIn(true);
    setLoginError('');

    try {
      const res = await fetch('http://localhost:8000/api/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password })
      });

      const data = await res.json();

      if (res.ok) {
        setIsLoggedIn(true);
        setPassword(''); // Clear password for security
        addLog(`Logged in as @${username}`, 'success');
        checkHealth(); // Refresh status
      } else {
        setLoginError(data.detail || 'Login failed');
        addLog(data.detail || 'Login failed', 'error');
      }
    } catch (e) {
      setLoginError('Network error. Please try again.');
      addLog('Login network error', 'error');
    } finally {
      setIsLoggingIn(false);
    }
  };

  const handleLogout = async () => {
    try {
      const res = await fetch('http://localhost:8000/api/logout', {
        method: 'POST'
      });

      if (res.ok) {
        setIsLoggedIn(false);
        setUsername('');
        setPassword('');
        addLog('Logged out successfully', 'info');
        checkHealth();
      }
    } catch (e) {
      addLog('Logout error', 'error');
    }
  };

  const addLog = (msg: string, type: 'info' | 'error' | 'success' = 'info') => {
    setLogs(prev => [{ id: Math.random().toString(), msg, type }, ...prev].slice(0, 10));
  };

  const handlePost = async () => {
    if (!postText) return;
    setLoading(true);
    try {
      const res = await fetch('http://localhost:8000/api/posts', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: postText })
      });
      const data = await res.json();
      if (res.ok) {
        addLog(`Post created! ID: ${data.media_id}`, 'success');
        setPostText('');
      } else {
        addLog(data.detail || 'Failed to post', 'error');
      }
    } catch (e) {
      addLog('Network error', 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleComment = async () => {
    if (!commentText || !postId) return;
    setLoading(true);
    try {
      const res = await fetch('http://localhost:8000/api/comments', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ post_id: postId, text: commentText })
      });
      const data = await res.json();
      if (res.ok) {
        addLog(`Comment added!`, 'success');
        setCommentText('');
      } else {
        addLog(data.detail || 'Failed to comment', 'error');
      }
    } catch (e) {
      addLog('Network error', 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleMonitor = async () => {
    if (!monitorId) return;
    setLoading(true);
    try {
      const res = await fetch(`http://localhost:8000/api/posts/${monitorId}/comments`);
      const data = await res.json();
      if (res.ok) {
        setMonitoredComments(data.comments || []);
        addLog(`Fetched ${data.count} comments for post ${monitorId}`, 'success');
      } else {
        addLog(data.detail || 'Failed to fetch comments', 'error');
      }
    } catch (e) {
      addLog('Network error', 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleFetchFeed = async () => {
    setLoading(true);
    try {
      const res = await fetch('http://localhost:8000/api/feed');
      const data = await res.json();
      if (res.ok) {
        setFeed(data.posts || []);
        addLog(`Fetched ${data.posts?.length || 0} recent posts`, 'success');
      } else {
        addLog('Failed to fetch feed', 'error');
      }
    } catch (e) {
      addLog('Network error fetching feed', 'error');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (activeTab === 'monitor' && feed.length === 0) {
      handleFetchFeed();
    }
  }, [activeTab, feed.length]); // Added feed.length to dependency array to re-fetch if feed is empty

  const handleAiGenerate = async () => {
    if (!aiPrompt) return;
    setLoading(true);
    try {
      const res = await fetch('http://localhost:8000/api/ai/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ prompt: aiPrompt })
      });
      const data = await res.json();
      if (res.ok) {
        setAiSuggestions(data.generated);
      }
    } catch (e) {
      addLog('AI Generation failed', 'error');
    } finally {
      setLoading(false);
    }
  };

  // Login Screen
  if (!isLoggedIn) {
    return (
      <div className="container" style={{ maxWidth: '450px', margin: '0 auto', padding: '20px', minHeight: '100vh', display: 'flex', flexDirection: 'column', justifyContent: 'center' }}>
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="glass"
          style={{ padding: '40px', borderRadius: '20px', textAlign: 'center' }}
        >
          <div style={{ marginBottom: '30px' }}>
            <Lock size={48} color="var(--primary)" style={{ margin: '0 auto 16px' }} />
            <h1 className="gradient-text" style={{ fontSize: '2.5rem', fontWeight: '800', margin: 0 }}>THREADS BOT</h1>
            <p style={{ color: 'var(--text-dim)', marginTop: '8px', fontSize: '1rem' }}>
              Login with your Threads credentials
            </p>
          </div>

          {loginError && (
            <div style={{
              padding: '12px',
              marginBottom: '20px',
              background: 'rgba(244, 63, 94, 0.1)',
              border: '1px solid rgba(244, 63, 94, 0.3)',
              borderRadius: '8px',
              color: '#f43f5e',
              fontSize: '0.9rem'
            }}>
              {loginError}
            </div>
          )}

          <div style={{ display: 'flex', flexDirection: 'column', gap: '16px', marginBottom: '24px' }}>
            <input
              className="input-field"
              type="text"
              placeholder="Username"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && handleLogin()}
              disabled={isLoggingIn}
              style={{ fontSize: '1rem', padding: '14px' }}
            />
            <input
              className="input-field"
              type="password"
              placeholder="Password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && handleLogin()}
              disabled={isLoggingIn}
              style={{ fontSize: '1rem', padding: '14px' }}
            />
          </div>

          <button
            className="btn-primary"
            onClick={handleLogin}
            disabled={isLoggingIn || !username || !password}
            style={{
              width: '100%',
              padding: '14px',
              fontSize: '1rem',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              gap: '8px'
            }}
          >
            {isLoggingIn ? (
              <>
                <RefreshCw className="animate-spin" size={18} />
                Logging in...
              </>
            ) : (
              <>
                <Lock size={18} />
                LOGIN
              </>
            )}
          </button>

          <p style={{ marginTop: '20px', fontSize: '0.8rem', color: 'var(--text-dim)' }}>
            Your credentials are used to authenticate with Threads.<br />
            Sessions are stored locally and securely.
          </p>
        </motion.div>
      </div>
    );
  }

  // Main App (when logged in)
  return (
    <div className="container" style={{ maxWidth: '1000px', margin: '0 auto', padding: '20px' }}>
      {/* Header */}
      <header className="animate-fade-in glass" style={{ marginBottom: '20px', padding: '20px', display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderRadius: '16px' }}>
        <div>
          <h1 className="gradient-text" style={{ fontSize: '2rem', fontWeight: '800', margin: 0 }}>THREADS BOT</h1>
          <p style={{ color: 'var(--text-dim)', marginTop: '4px', fontSize: '0.9rem' }}>
            {status.username ? `Logged in as @${status.username}` : 'Not connected'}
          </p>
        </div>
        <div style={{ display: 'flex', gap: '10px' }}>
          <div className="glass" style={{ padding: '8px 16px', borderRadius: '20px', display: 'flex', alignItems: 'center', gap: '8px', background: 'rgba(0,0,0,0.2)' }}>
            <div style={{ width: '8px', height: '8px', borderRadius: '50%', background: status.bot_status === 'connected' ? '#10b981' : '#f43f5e' }}></div>
            <span style={{ fontSize: '0.8rem', fontWeight: '600' }}>{status.bot_status.toUpperCase()}</span>
          </div>
          <button
            onClick={handleLogout}
            className="glass"
            style={{
              padding: '8px 16px',
              borderRadius: '20px',
              background: 'rgba(244, 63, 94, 0.1)',
              border: '1px solid rgba(244, 63, 94, 0.3)',
              color: '#f43f5e',
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              gap: '6px',
              fontSize: '0.8rem',
              fontWeight: '600'
            }}
          >
            <LogOut size={14} />
            LOGOUT
          </button>
        </div>
      </header>

      <div style={{ display: 'grid', gridTemplateColumns: 'minmax(0, 1fr) 300px', gap: '20px' }}>
        <main>
          {/* Tabs */}
          <div className="glass" style={{ padding: '6px', marginBottom: '20px', display: 'flex', gap: '4px', borderRadius: '12px' }}>
            {[
              { id: 'post', icon: Send, label: 'Compose' },
              { id: 'comment', icon: MessageSquare, label: 'Reply' },
              { id: 'monitor', icon: Monitor, label: 'Monitor' }
            ].map(tab => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id as any)}
                className={`tab-btn ${activeTab === tab.id ? 'active' : ''}`}
                style={{
                  flex: 1,
                  padding: '12px',
                  borderRadius: '8px',
                  border: 'none',
                  background: activeTab === tab.id ? 'rgba(255,255,255,0.1)' : 'transparent',
                  color: activeTab === tab.id ? 'white' : 'var(--text-dim)',
                  cursor: 'pointer',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  gap: '8px',
                  fontWeight: '500',
                  transition: 'all 0.2s'
                }}
              >
                <tab.icon size={18} /> {tab.label}
              </button>
            ))}
          </div>

          {/* Content Area */}
          <AnimatePresence mode="wait">
            {activeTab === 'post' && (
              <motion.div
                key="post"
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -10 }}
                className="glass"
                style={{ padding: '24px', borderRadius: '16px' }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '16px' }}>
                  <h3 style={{ display: 'flex', alignItems: 'center', gap: '8px', margin: 0 }}><Send size={20} color="var(--primary)" /> NEW THREAD</h3>
                  <button
                    onClick={() => setShowAi(!showAi)}
                    style={{ background: 'linear-gradient(135deg, #6366f1, #a855f7)', border: 'none', padding: '6px 12px', borderRadius: '20px', color: 'white', display: 'flex', alignItems: 'center', gap: '6px', fontSize: '0.8rem', cursor: 'pointer' }}
                  >
                    <Sparkles size={14} /> AI Assist
                  </button>
                </div>

                {showAi && (
                  <div className="glass" style={{ marginBottom: '20px', padding: '16px', background: 'rgba(99, 102, 241, 0.1)', borderRadius: '12px', border: '1px solid rgba(99, 102, 241, 0.2)' }}>
                    <div style={{ display: 'flex', gap: '8px' }}>
                      <input
                        className="input-field"
                        placeholder="What should we post about?"
                        value={aiPrompt}
                        onChange={e => setAiPrompt(e.target.value)}
                        style={{ flex: 1 }}
                      />
                      <button className="btn-primary" onClick={handleAiGenerate} disabled={loading}>
                        {loading ? <RefreshCw className="animate-spin" size={16} /> : 'Generate'}
                      </button>
                    </div>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', marginTop: '12px' }}>
                      {aiSuggestions.map((s, i) => (
                        <div key={i}
                          onClick={() => setPostText(s.text)}
                          style={{ padding: '10px', background: 'rgba(0,0,0,0.2)', borderRadius: '8px', cursor: 'pointer', fontSize: '0.9rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}
                          className="hover-bright"
                        >
                          {s.text}
                          <Copy size={14} color="var(--text-dim)" />
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                <textarea
                  className="input-field"
                  rows={6}
                  placeholder="What's happening?"
                  value={postText}
                  onChange={(e) => setPostText(e.target.value)}
                  style={{ resize: 'none', fontSize: '1.1rem', lineHeight: '1.5' }}
                />

                <div style={{ marginTop: '16px', display: 'flex', justifyContent: 'flex-end' }}>
                  <button className="btn-primary" onClick={handlePost} disabled={loading || !postText} style={{ padding: '10px 24px', fontSize: '1rem' }}>
                    {loading ? <RefreshCw className="animate-spin" size={18} /> : <Send size={18} />}
                    PUBLISH
                  </button>
                </div>
              </motion.div>
            )}

            {activeTab === 'comment' && (
              <motion.div
                key="comment"
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -10 }}
                className="glass"
                style={{ padding: '24px', borderRadius: '16px' }}
              >
                <h3 style={{ marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '8px' }}><MessageSquare size={20} color="var(--secondary)" /> REPLY TO THREAD</h3>
                <input
                  className="input-field"
                  placeholder="Paste Thread ID here..."
                  value={postId}
                  onChange={(e) => setPostId(e.target.value)}
                  style={{ marginBottom: '16px' }}
                />
                <textarea
                  className="input-field"
                  rows={4}
                  placeholder="Write your reply..."
                  value={commentText}
                  onChange={(e) => setCommentText(e.target.value)}
                  style={{ resize: 'none' }}
                />
                <div style={{ marginTop: '16px', display: 'flex', justifyContent: 'flex-end' }}>
                  <button className="btn-primary" onClick={handleComment} disabled={loading || !commentText || !postId}>
                    {loading ? <RefreshCw className="animate-spin" size={18} /> : <MessageSquare size={18} />}
                    REPLY
                  </button>
                </div>
              </motion.div>
            )}

            {activeTab === 'monitor' && (
              <motion.div
                key="monitor"
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -10 }}
                className="glass"
                style={{ padding: '24px', borderRadius: '16px' }}
              >
                <div style={{ display: 'flex', gap: '10px', marginBottom: '20px' }}>
                  <input
                    className="input-field"
                    placeholder="Thread ID to monitor"
                    value={monitorId}
                    onChange={(e) => setMonitorId(e.target.value)}
                    style={{ flex: 1 }}
                  />
                  <button className="btn-primary" onClick={handleMonitor} disabled={loading || !monitorId}>
                    <RefreshCw size={18} className={loading ? "animate-spin" : ""} /> FETCH
                  </button>
                  <button onClick={handleFetchFeed} style={{ background: 'transparent', border: 'none', color: 'var(--text-dim)', cursor: 'pointer' }} title="Refresh Feed">
                    <RefreshCw size={16} />
                  </button>
                </div>

                <div style={{ display: 'grid', gridTemplateColumns: 'minmax(200px, 1fr) 2fr', gap: '20px' }}>
                  {/* Feed List */}
                  <div style={{ borderRight: '1px solid rgba(255,255,255,0.1)', paddingRight: '20px', maxHeight: '500px', overflowY: 'auto' }}>
                    <h4 style={{ marginBottom: '12px', color: 'var(--text-dim)', fontSize: '0.8rem', textTransform: 'uppercase', letterSpacing: '1px' }}>Recent Threads</h4>
                    {feed.length === 0 && <p style={{ fontSize: '0.8rem', color: 'var(--text-dim)', fontStyle: 'italic' }}>Loading posts...</p>}
                    {feed.map(post => (
                      <div
                        key={post.id}
                        onClick={() => { setMonitorId(post.id); handleMonitor(); }}
                        className="hover-bright"
                        style={{
                          padding: '10px',
                          borderRadius: '8px',
                          cursor: 'pointer',
                          marginBottom: '8px',
                          background: monitorId === post.id ? 'rgba(99, 102, 241, 0.2)' : 'transparent',
                          border: monitorId === post.id ? '1px solid rgba(99, 102, 241, 0.4)' : 'none'
                        }}
                      >
                        <p style={{ margin: 0, fontSize: '0.85rem', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                          {post.text || 'Media Post'}
                        </p>
                        <span style={{ fontSize: '0.7rem', color: 'var(--text-dim)' }}>
                          {new Date(post.created_at * 1000).toLocaleDateString()}
                        </span>
                      </div>
                    ))}
                  </div>

                  {/* Comments Area */}
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '10px', maxHeight: '500px', overflowY: 'auto' }}>
                    <h4 style={{ marginBottom: '12px', color: 'var(--text-dim)', fontSize: '0.8rem', textTransform: 'uppercase', letterSpacing: '1px' }}>Comments</h4>
                    {monitoredComments.length === 0 ? (
                      <div style={{ textAlign: 'center', color: 'var(--text-dim)', padding: '40px' }}>
                        Select a post to view comments
                      </div>
                    ) : (
                      monitoredComments.map((comment: any) => (
                        <div key={comment.pk} className="glass" style={{ padding: '12px', background: 'rgba(255,255,255,0.03)', borderRadius: '8px' }}>
                          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '6px' }}>
                            <span style={{ fontWeight: 'bold', fontSize: '0.9rem' }}>@{comment.user.username}</span>
                            <div style={{ display: 'flex', gap: '8px' }}>
                              <span style={{ fontSize: '0.8rem', color: 'var(--text-dim)' }}>ID: {comment.pk}</span>
                            </div>
                          </div>
                          <p style={{ margin: 0, fontSize: '0.95rem' }}>{comment.text}</p>
                          <button
                            onClick={() => {
                              setActiveTab('comment');
                              setPostId(comment.pk);
                              setCommentText(`@${comment.user.username} `);
                            }}
                            style={{ marginTop: '8px', background: 'transparent', border: '1px solid var(--text-dim)', color: 'var(--text-dim)', padding: '4px 10px', borderRadius: '4px', fontSize: '0.8rem', cursor: 'pointer' }}
                          >
                            Reply
                          </button>
                        </div>
                      ))
                    )}
                  </div>
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </main>

        <aside>
          <div className="glass" style={{ padding: '20px', height: '100%', borderRadius: '16px', display: 'flex', flexDirection: 'column' }}>
            <h3 style={{ fontSize: '0.9rem', color: 'var(--text-dim)', marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Terminal size={16} /> SYSTEM LOGS
            </h3>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '10px', flex: 1, overflowY: 'auto' }}>
              {logs.length === 0 && <p style={{ fontSize: '0.8rem', color: 'var(--text-dim)', fontStyle: 'italic' }}>System ready.</p>}
              {logs.map(log => (
                <div key={log.id} style={{ fontSize: '0.8rem', padding: '10px', borderRadius: '8px', background: 'rgba(0,0,0,0.2)', borderLeft: `3px solid ${log.type === 'success' ? '#10b981' : log.type === 'error' ? '#f43f5e' : 'var(--primary)'}` }}>
                  {log.msg}
                </div>
              ))}
            </div>
          </div>
        </aside>
      </div>

      <style>{`
         .animate-spin { animation: spin 1s linear infinite; }
         @keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
         .hover-bright:hover { background: rgba(255,255,255,0.1) !important; }
      `}</style>
    </div>
  );
};

export default App;
