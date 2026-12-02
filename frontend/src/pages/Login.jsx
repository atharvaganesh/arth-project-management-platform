/*import { useState } from 'react';
import { Link, Navigate, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { errorMessage } from '../services/api';
export default function Login() {
  const { user, login } = useAuth(); const navigate = useNavigate();
  const [form, setForm] = useState({ email: '', password: '' }); const [error, setError] = useState(''); const [busy, setBusy] = useState(false);
  if (user) return <Navigate to="/dashboard" replace />;
  const submit = async (e) => { e.preventDefault(); setError(''); setBusy(true); try { await login(form.email, form.password); navigate('/dashboard'); } catch (err) { setError(errorMessage(err)); } finally { setBusy(false); } };
  return <div className="auth-screen"><section className="auth-panel"><div className="brand"><span className="brand-mark">A</span><span>ARTH<span className="brand-sub">Project Management Platform</span></span></div><div className="auth-copy"><span className="eyebrow">YOUR WORKSPACE, IN SYNC</span><h1>Make progress<br/><em>visible.</em></h1><p>Bring projects, people and priorities together in one clear workspace.</p></div><div className="auth-foot">Project management made purposeful.</div></section><section className="auth-form-side"><form className="auth-form" onSubmit={submit}><span className="eyebrow">WELCOME BACK</span><h2>Sign in to your account</h2><p className="muted">Enter your details to continue to your workspace.</p>{error && <div className="alert error">{error}</div>}<label>Email address<input type="email" required autoComplete="email" value={form.email} onChange={e => setForm({...form,email:e.target.value})} placeholder="you@company.com"/></label><label>Password<input type="password" required autoComplete="current-password" value={form.password} onChange={e => setForm({...form,password:e.target.value})} placeholder="Enter your password"/></label><button className="primary-button full" disabled={busy}>{busy ? 'Signing in…' : 'Sign in →'}</button><p className="auth-switch">New to ARTH? <Link to="/register">Create an account</Link></p></form></section></div>;
}*/

import { useState } from 'react';
import { Link, Navigate, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { errorMessage } from '../services/api';

export default function Login() {
  const { user, login } = useAuth();
  const navigate = useNavigate();

  const [form, setForm] = useState({
    email: '',
    password: '',
  });

  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  if (user) {
    return <Navigate to="/dashboard" replace />;
  }

  const handleChange = (e) => {
    const { name, value } = e.target;

    setForm((prev) => ({
      ...prev,
      [name]: value,
    }));
  };

  const submit = async (e) => {
    e.preventDefault();
    setError('');
    setBusy(true);

    try {
      await login(form.email.trim(), form.password);
      navigate('/dashboard', { replace: true });
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="auth-screen">

      {/* Left branding panel */}
      <section className="auth-panel">

        <div className="brand">
          <span className="brand-mark">A</span>

          <span>
            ARTH
            <span className="brand-sub">
              Project Management Platform
            </span>
          </span>
        </div>

        <div className="auth-copy">
          <span className="eyebrow">
            YOUR WORKSPACE, IN SYNC
          </span>

          <h1>
            Make progress
            <br />
            <em>visible.</em>
          </h1>

          <p>
            Bring projects, people and priorities together
            in one clear workspace.
          </p>
        </div>

        <div className="auth-foot">
          Project management made purposeful.
        </div>

      </section>

      {/* Login form */}
      <section className="auth-form-side">

        <form className="auth-form" onSubmit={submit}>

          <span className="eyebrow">
            WELCOME BACK
          </span>

          <h2>Sign in to your account</h2>

          <p className="muted">
            Enter your details to continue to your workspace.
          </p>

          {error && (
            <div className="alert error" role="alert">
              {error}
            </div>
          )}

          {/* Email */}
          <label htmlFor="login-email">
            Email address

            <input
              id="login-email"
              type="email"
              name="email"
              required
              autoComplete="email"
              value={form.email}
              onChange={handleChange}
              placeholder="you@company.com"
            />
          </label>

          {/* Password */}
          <label htmlFor="login-password">
            Password

            <input
              id="login-password"
              type="password"
              name="password"
              required
              autoComplete="current-password"
              value={form.password}
              onChange={handleChange}
              placeholder="Enter your password"
            />
          </label>

          {/* Forgot Password */}
          <div className="auth-password-row">
            <Link
              to="/forgot-password"
              className="forgot-password-link"
            >
              Forgot password?
            </Link>
          </div>

          {/* Login button */}
          <button
            type="submit"
            className="primary-button full"
            disabled={busy}
          >
            {busy ? 'Signing in...' : 'Sign in →'}
          </button>

          {/* Registration link */}
          <p className="auth-switch">
            New to ARTH?{' '}
            <Link to="/register">
              Create an account
            </Link>
          </p>

        </form>

      </section>

    </div>
  );
}

