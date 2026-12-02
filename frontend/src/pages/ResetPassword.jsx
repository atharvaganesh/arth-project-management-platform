
import { useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { errorMessage } from '../services/api';

export default function ResetPassword() {
  const [searchParams] = useSearchParams();
  const token = searchParams.get('token') || '';

  const { resetPassword } = useAuth();

  const [form, setForm] = useState({
    password: '',
    confirmPassword: '',
  });

  const [showPasswords, setShowPasswords] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState(false);

  const handleChange = (e) => {
    const { name, value } = e.target;

    setForm((prev) => ({
      ...prev,
      [name]: value,
    }));

    if (error) setError('');
  };

  const submit = async (e) => {
    e.preventDefault();
    setError('');

    if (!token.trim()) {
      setError(
        'Password reset link is missing or invalid. Request a new link.'
      );
      return;
    }

    if (form.password.length < 8) {
      setError('Password must contain at least 8 characters.');
      return;
    }

    if (form.password.length > 128) {
      setError('Password cannot exceed 128 characters.');
      return;
    }

    if (form.password !== form.confirmPassword) {
      setError('New password and confirmation password do not match.');
      return;
    }

    setBusy(true);

    try {
      await resetPassword(token, form.password);

      setSuccess(true);
      setForm({
        password: '',
        confirmPassword: '',
      });
    } catch (err) {
      setError(
        errorMessage(err) || 'Unable to reset your password. Please try again.'
      );
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="auth-screen">
      {/* ARTH Branding */}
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
            SECURE ACCOUNT ACCESS
          </span>

          <h1>
            A fresh start
            <br />
            <em>begins here.</em>
          </h1>

          <p>
            Create a new password and get back to
            managing your projects with ARTH.
          </p>
        </div>

        <div className="auth-foot">
          Project management made purposeful.
        </div>
      </section>

      {/* Reset Password Form */}
      <section className="auth-form-side">
        <form className="auth-form" onSubmit={submit}>
          <span className="eyebrow">
            RESET PASSWORD
          </span>

          <h2>
            {success
              ? 'Password updated!'
              : 'Create a new password'}
          </h2>

          <p className="muted">
            {success
              ? 'Your ARTH account password has been changed successfully.'
              : 'Choose a strong password to secure your account.'}
          </p>

          {error && (
            <div className="alert error" role="alert">
              {error}
            </div>
          )}

          {success ? (
            <>
              <div className="alert success" role="status">
                Your password has been reset. You can now sign in
                using your new password.
              </div>

              <Link
                to="/login"
                className="primary-button full reset-login-button"
              >
                Continue to sign in →
              </Link>
            </>
          ) : !token ? (
            <>
              <div className="alert error" role="alert">
                This password reset link is missing its token.
                Please request a new reset link.
              </div>

              <Link
                to="/forgot-password"
                className="primary-button full reset-login-button"
              >
                Request a new reset link →
              </Link>
            </>
          ) : (
            <>
              {/* New Password */}
              <label htmlFor="reset-password">
                New password

                <div className="password-input-wrap">
                  <input
                    id="reset-password"
                    name="password"
                    type={showPasswords ? 'text' : 'password'}
                    required
                    minLength={8}
                    maxLength={128}
                    autoComplete="new-password"
                    value={form.password}
                    onChange={handleChange}
                    placeholder="Enter your new password"
                  />
                </div>
              </label>

              {/* Confirm Password */}
              <label htmlFor="reset-confirm-password">
                Confirm new password

                <div className="password-input-wrap">
                  <input
                    id="reset-confirm-password"
                    name="confirmPassword"
                    type={showPasswords ? 'text' : 'password'}
                    required
                    minLength={8}
                    maxLength={128}
                    autoComplete="new-password"
                    value={form.confirmPassword}
                    onChange={handleChange}
                    placeholder="Re-enter your new password"
                  />

                  <button
                    type="button"
                    className="password-toggle"
                    onClick={() =>
                      setShowPasswords((prev) => !prev)
                    }
                    aria-label={
                      showPasswords ? 'Hide passwords' : 'Show passwords'
                    }
                    aria-pressed={showPasswords}
                  >
                    {showPasswords ? 'Hide' : 'Show'}
                  </button>
                </div>
              </label>

              <p className="password-hint">
                Use a password between 8 and 128 characters.
              </p>

              <button
                type="submit"
                className="primary-button full"
                disabled={
                  busy ||
                  !form.password ||
                  !form.confirmPassword
                }
              >
                {busy ? 'Updating password...' : 'Reset password →'}
              </button>

              <p className="auth-switch">
                Remember your password?{' '}
                <Link to="/login">
                  Back to sign in
                </Link>
              </p>
            </>
          )}
        </form>
      </section>
    </div>
  );
}
