import React, { useEffect, useState } from 'react';
import { createRoot } from 'react-dom/client';
import './style.css';

async function api(path, { method = 'GET', token, body } = {}) {
  const headers = {};
  if (token) headers.Authorization = `Bearer ${token}`;
  if (body) headers['Content-Type'] = 'application/json';

  let response;
  try {
    response = await fetch(`/api${path}`, {
      method,
      headers,
      body: body ? JSON.stringify(body) : undefined,
    });
  } catch {
    throw new Error('Could not reach the task demo API.');
  }

  if (response.status === 204) return;
  const data = await response.json().catch(() => null);
  if (!response.ok || data === null) {
    const detail = typeof data?.detail === 'string' ? data.detail : 'The request could not be completed.';
    const error = new Error(detail);
    error.status = response.status;
    throw error;
  }
  return data;
}

function Login({ onLogin, notice }) {
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  async function submit(event) {
    event.preventDefault();
    const fields = new FormData(event.currentTarget);
    setError('');
    setBusy(true);
    try {
      const { token } = await api('/auth/login', {
        method: 'POST',
        body: { username: fields.get('username'), password: fields.get('password') },
      });
      onLogin(token);
    } catch (failure) {
      setError(failure.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="panel login" aria-labelledby="login-heading">
      <h1 id="login-heading">Log in</h1>
      {notice && <p role="status">{notice}</p>}
      <form onSubmit={submit}>
        <label htmlFor="username">Username</label>
        <input id="username" name="username" autoComplete="username" required />
        <label htmlFor="password">Password</label>
        <input id="password" name="password" type="password" autoComplete="current-password" required />
        {error && <p className="error" role="alert">{error}</p>}
        <button className="primary" disabled={busy}>Log in</button>
      </form>
    </section>
  );
}

const filters = [
  { value: '', label: 'All', empty: 'No tasks yet. Add a task to get started.' },
  { value: 'open', label: 'Open', empty: 'No open tasks. Add a task or reopen a completed one.' },
  { value: 'completed', label: 'Completed', empty: 'No completed tasks. Mark an open task complete to see it here.' },
];

function TaskBoard({ token, onLogout }) {
  const [filter, setFilter] = useState(filters[0]);
  const [tasks, setTasks] = useState([]);
  const [title, setTitle] = useState('');
  const [titleError, setTitleError] = useState('');
  const [listError, setListError] = useState('');
  const [actionError, setActionError] = useState('');
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [revision, setRevision] = useState(0);

  useEffect(() => {
    let active = true;
    const query = filter.value ? `?status=${filter.value}` : '';
    api(`/tasks${query}`, { token })
      .then((items) => { if (active) setTasks(items); })
      .catch((failure) => {
        if (!active) return;
        if (failure.status === 401) onLogout('Your session ended. Log in again.');
        else setListError(failure.message);
      })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [filter, onLogout, revision, token]);

  function reload() {
    setLoading(true);
    setListError('');
    setRevision((current) => current + 1);
  }

  async function changeTask(path, method, body) {
    setActionError('');
    setBusy(true);
    try {
      await api(path, { method, token, body });
      reload();
      return true;
    } catch (failure) {
      if (failure.status === 401) onLogout('Your session ended. Log in again.');
      else setActionError(failure.message);
      return false;
    } finally {
      setBusy(false);
    }
  }

  async function createTask(event) {
    event.preventDefault();
    const trimmed = title.trim();
    if (!trimmed) {
      setTitleError('Enter a task title.');
      return;
    }
    setTitleError('');
    if (await changeTask('/tasks', 'POST', { title: trimmed })) setTitle('');
  }

  async function logout() {
    setBusy(true);
    setActionError('');
    try {
      await api('/auth/logout', { method: 'POST', token });
      onLogout();
    } catch (failure) {
      if (failure.status === 401) onLogout();
      else setActionError(failure.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="panel" aria-labelledby="tasks-heading">
      <div className="heading-row">
        <h1 id="tasks-heading">Tasks</h1>
        <button type="button" onClick={logout} disabled={busy}>Log out</button>
      </div>
      <form onSubmit={createTask} noValidate>
        <label htmlFor="task-title">Task title</label>
        <div className="add-row">
          <input id="task-title" value={title} required disabled={busy}
            onChange={(event) => { setTitle(event.target.value); setTitleError(''); }}
            aria-invalid={Boolean(titleError)} aria-describedby={titleError ? 'title-error' : undefined} />
          <button className="primary" disabled={busy}>Add task</button>
        </div>
        {titleError && <p id="title-error" className="error" role="alert">{titleError}</p>}
      </form>
      {actionError && <p className="error" role="alert">{actionError}</p>}
      <div className="filters" role="group" aria-label="Filter tasks">
        {filters.map((option) => (
          <button key={option.label} type="button" aria-pressed={filter === option} onClick={() => {
            if (filter === option) return;
            setLoading(true);
            setListError('');
            setFilter(option);
          }}>{option.label}</button>
        ))}
      </div>
      {loading && <p role="status">Loading tasks…</p>}
      {!loading && listError && <p className="error" role="alert">{listError}</p>}
      {!loading && !listError && tasks.length === 0 && <p className="empty">{filter.empty}</p>}
      {!loading && !listError && tasks.length > 0 && (
        <ul className="task-list" aria-label="Tasks">
          {tasks.map((task) => {
            const completed = task.status === 'completed';
            return (
              <li key={task.id}>
                <div className="task-text">
                  <strong>{task.title}</strong>
                  <span>{completed ? 'Completed' : 'Open'}</span>
                </div>
                <button type="button" disabled={busy} onClick={() => changeTask(
                  `/tasks/${task.id}`, 'PATCH', { status: completed ? 'open' : 'completed' },
                )}>{completed ? 'Reopen' : 'Mark complete'}</button>
              </li>
            );
          })}
        </ul>
      )}
    </section>
  );
}

function App() {
  const [session, setSession] = useState({ token: '', notice: '' });
  return (
    <main>
      <p className="brand">ReviewPilot <span>Task demo</span></p>
      {session.token ? (
        <TaskBoard token={session.token} onLogout={(notice = '') => setSession({ token: '', notice })} />
      ) : (
        <Login notice={session.notice} onLogin={(token) => setSession({ token, notice: '' })} />
      )}
    </main>
  );
}

createRoot(document.getElementById('root')).render(<App />);
