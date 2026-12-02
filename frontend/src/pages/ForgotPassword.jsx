
import { useState } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { errorMessage } from '../services/api';
export default function ForgotPassword() {
  const [email, setEmail] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [message, setMessage] = useState('');
  const [resetUrl, setResetUrl] = useState('');
  const { forgotPassword } = useAuth();
  const submit = async (e) => {
    e.preventDefault();

    setError('');
    setMessage('');
    setResetUrl('');
    setBusy(true);

    try {
      const result = await forgotPassword(email);

      setMessage(
        'If an account exists with this email address, password reset instructions are available.'
      );

      // Development mode only.
      // The backend must expose this link only in development.
      if (
        import.meta.env.DEV &&
        typeof result?.reset_url === 'string'
      ) {
        setResetUrl(result.reset_url);
      }

    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="auth-screen">

      {/* ARTH branding panel */}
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
            ACCOUNT RECOVERY
          </span>

          <h1>
            Get back
            <br />
            <em>on track.</em>
          </h1>

          <p>
            Recover access to your workspace and continue
            managing your projects with ARTH.
          </p>
        </div>

        <div className="auth-foot">
          Project management made purposeful.
        </div>

      </section>

      {/* Forgot password form */}
      <section className="auth-form-side">

        <form className="auth-form" onSubmit={submit}>

          <span className="eyebrow">
            FORGOT PASSWORD
          </span>

          <h2>Reset your password</h2>

          <p className="muted">
            Enter the email address associated with your
            ARTH account. We'll help you recover access.
          </p>

          {error && (
            <div className="alert error" role="alert">
              {error}
            </div>
          )}

          {message && (
            <div className="alert success" role="status">
              {message}
            </div>
          )}

          <label htmlFor="forgot-email">
            Email address

            <input
              id="forgot-email"
              type="email"
              required
              autoComplete="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="you@company.com"
            />
          </label>

          <button
            type="submit"
            className="primary-button full"
            disabled={busy || !email.trim()}
          >
            {busy ? 'Sending instructions...' : 'Continue →'}
          </button>

          {/* Development reset link */}
          {resetUrl && (
            <div className="development-reset">
              <strong>Development reset link</strong>

              <p>
                Email delivery is not configured for this
                development environment.
              </p>

              <a
                href={resetUrl}
                className="primary-button full"
              >
                Open password reset page →
              </a>
            </div>
          )}

          <p className="auth-switch">
            Remember your password?{' '}
            <Link to="/login">
              Back to sign in
            </Link>
          </p>

        </form>

      </section>

    </div>
  );
}
