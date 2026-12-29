import { useState } from 'react';
import { ArrowLeft, CheckCircle2, Eye, EyeOff, KeyRound, LogIn, UserPlus } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

import { useAuthStore } from '../../../app/authStore';
import { Button } from '../../../components/ui/Button';
import { Input } from '../../../components/ui/Input';
import { cn } from '../../../utils/cn';
import { getApiErrorMessage } from '../../../utils/errors';
import {
  checkEmailExists,
  fetchMe,
  forgotPassword,
  loginUser,
  registerUser,
} from '../api/authApi';

function PasswordInput({
  id,
  label,
  value,
  onChange,
  placeholder,
  autoComplete,
  hint,
  headerAction,
}) {
  const [visible, setVisible] = useState(false);

  return (
    <div className="space-y-1.5">
      <div className="flex items-center justify-between gap-2">
        <label
          htmlFor={id}
          className="block text-sm font-medium text-slate-700 dark:text-slate-300"
        >
          {label}
        </label>
        {headerAction}
      </div>
      <div className="relative">
        <input
          id={id}
          type={visible ? 'text' : 'password'}
          autoComplete={autoComplete}
          minLength={6}
          placeholder={placeholder}
          value={value}
          onChange={onChange}
          required
          className="block w-full min-h-11 rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 pr-11 text-sm text-slate-900 placeholder:text-slate-400 shadow-xs transition-colors focus:border-teal-600 focus:outline-none focus:ring-2 focus:ring-teal-100 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100"
        />
        <button
          type="button"
          onClick={() => setVisible((prev) => !prev)}
          aria-label={visible ? 'Hide password' : 'Show password'}
          className="absolute inset-y-0 right-0 flex items-center px-3 text-slate-400 hover:text-slate-700 dark:hover:text-slate-200 cursor-pointer"
        >
          {visible ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
        </button>
      </div>
      {hint && <p className="text-xs text-slate-500 dark:text-slate-400">{hint}</p>}
    </div>
  );
}

export function AuthForm() {
  const navigate = useNavigate();
  const { setSession, setProfiles } = useAuthStore();

  const [mode, setMode] = useState('create'); // 'create' | 'login' | 'forgot'
  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [phone, setPhone] = useState('');
  const [loginIdentifier, setLoginIdentifier] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [emailCheckState, setEmailCheckState] = useState(null); // null | 'checking' | 'valid' | 'invalid'
  const [emailCheckMessage, setEmailCheckMessage] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');

  const isCreate = mode === 'create';
  const isForgot = mode === 'forgot';

  function switchMode(nextMode) {
    if (nextMode === 'forgot' && loginIdentifier.includes('@') && !email) {
      setEmail(loginIdentifier.trim());
    }
    setMode(nextMode);
    setPassword('');
    setConfirmPassword('');
    setError('');
    setNotice('');
    setEmailCheckState(null);
    setEmailCheckMessage('');
  }

  async function handleEmailBlur() {
    const trimmed = email.trim();
    if (!trimmed || !trimmed.includes('@')) {
      setEmailCheckState(null);
      setEmailCheckMessage('');
      return;
    }

    setEmailCheckState('checking');
    setEmailCheckMessage('Verifying email domain...');
    try {
      const result = await checkEmailExists(trimmed);
      if (result.already_registered) {
        setEmailCheckState('invalid');
        setEmailCheckMessage('This email is already registered. Please switch to Login.');
      } else {
        setEmailCheckState('valid');
        setEmailCheckMessage('Verified email domain.');
      }
    } catch (err) {
      setEmailCheckState('invalid');
      setEmailCheckMessage(getApiErrorMessage(err));
    }
  }

  async function handleAuthSubmit(event) {
    event.preventDefault();
    setError('');
    setNotice('');
    setIsSubmitting(true);

    try {
      const authData = isCreate
        ? await registerUser({ fullName, email, phone, password })
        : await loginUser({ identifier: loginIdentifier, password });

      setSession({
        accessToken: authData.access_token,
        user: authData.user,
      });
      const meData = await fetchMe();
      setProfiles(meData.profiles || []);
      navigate('/', { replace: true });
    } catch (err) {
      setError(getApiErrorMessage(err));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleResetSubmit(event) {
    event.preventDefault();
    setError('');
    setNotice('');

    if (password !== confirmPassword) {
      setError('New password and confirmation do not match.');
      return;
    }

    setIsSubmitting(true);
    try {
      const result = await forgotPassword({
        email,
        phone,
        newPassword: password,
      });
      setMode('login');
      setLoginIdentifier(result.email);
      setPassword('');
      setConfirmPassword('');
      setNotice('Password updated! You can now log in with your new password.');
    } catch (err) {
      setError(getApiErrorMessage(err));
    } finally {
      setIsSubmitting(false);
    }
  }

  if (isForgot) {
    return (
      <form onSubmit={handleResetSubmit} className="space-y-4">
        <div className="space-y-1">
          <h2 className="text-lg font-semibold text-slate-900 dark:text-white">
            Reset your password
          </h2>
          <p className="text-sm text-slate-600 dark:text-slate-300">
            Verify your registered email ID and phone number to set a new password.
          </p>
        </div>

        <Input
          id="reset-email"
          label="Registered Email ID"
          type="email"
          autoComplete="email"
          placeholder="you@example.com"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          required
        />

        <Input
          id="reset-phone"
          label="Registered Phone number"
          type="tel"
          autoComplete="tel"
          placeholder="+91 98765 43210"
          value={phone}
          onChange={(e) => setPhone(e.target.value)}
          required
        />

        <PasswordInput
          id="reset-new-password"
          label="New password"
          autoComplete="new-password"
          placeholder="At least 6 characters"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />

        <PasswordInput
          id="reset-confirm-password"
          label="Confirm new password"
          autoComplete="new-password"
          placeholder="Re-enter new password"
          value={confirmPassword}
          onChange={(e) => setConfirmPassword(e.target.value)}
        />

        {error && (
          <p className="rounded-xl bg-rose-50 px-3.5 py-2.5 text-sm font-medium text-rose-700 dark:bg-rose-950/60 dark:text-rose-300">
            {error}
          </p>
        )}

        <Button type="submit" size="lg" className="w-full" disabled={isSubmitting}>
          <KeyRound className="h-4 w-4" />
          {isSubmitting ? 'Updating password...' : 'Update Password'}
        </Button>

        <button
          type="button"
          onClick={() => switchMode('login')}
          className="inline-flex w-full items-center justify-center gap-1.5 pt-1 text-sm font-medium text-slate-600 hover:text-slate-900 dark:text-slate-300 dark:hover:text-white cursor-pointer"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to Login
        </button>
      </form>
    );
  }

  return (
    <div className="space-y-5">
      <div
        role="tablist"
        aria-label="Authentication mode"
        className="grid grid-cols-2 gap-1.5 rounded-xl bg-slate-100 p-1 dark:bg-slate-800"
      >
        <button
          type="button"
          role="tab"
          aria-selected={isCreate}
          onClick={() => switchMode('create')}
          className={cn(
            'rounded-lg py-2 text-sm font-semibold transition-all cursor-pointer',
            isCreate
              ? 'bg-white text-teal-700 shadow-xs dark:bg-slate-900 dark:text-teal-300'
              : 'text-slate-600 hover:text-slate-900 dark:text-slate-300 dark:hover:text-white',
          )}
        >
          Create Account
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={!isCreate}
          onClick={() => switchMode('login')}
          className={cn(
            'rounded-lg py-2 text-sm font-semibold transition-all cursor-pointer',
            !isCreate
              ? 'bg-white text-teal-700 shadow-xs dark:bg-slate-900 dark:text-teal-300'
              : 'text-slate-600 hover:text-slate-900 dark:text-slate-300 dark:hover:text-white',
          )}
        >
          Login
        </button>
      </div>

      {notice && (
        <p className="rounded-xl bg-teal-50 px-3.5 py-2.5 text-sm font-medium text-teal-800 dark:bg-teal-950/60 dark:text-teal-300">
          {notice}
        </p>
      )}

      <form onSubmit={handleAuthSubmit} className="space-y-4">
        {isCreate ? (
          <>
            <Input
              id="auth-full-name"
              label="Full name"
              type="text"
              autoComplete="name"
              placeholder="e.g., Aarav Sharma"
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              required
            />

            <div className="space-y-1">
              <Input
                id="auth-email"
                label="Email ID"
                type="email"
                autoComplete="email"
                placeholder="you@example.com"
                value={email}
                onChange={(e) => {
                  setEmail(e.target.value);
                  if (emailCheckState) {
                    setEmailCheckState(null);
                    setEmailCheckMessage('');
                  }
                }}
                onBlur={handleEmailBlur}
                error={emailCheckState === 'invalid' ? emailCheckMessage : undefined}
                required
              />
              {emailCheckState === 'checking' && (
                <p className="text-xs text-slate-500 dark:text-slate-400">{emailCheckMessage}</p>
              )}
              {emailCheckState === 'valid' && (
                <p className="flex items-center gap-1 text-xs font-medium text-teal-700 dark:text-teal-400">
                  <CheckCircle2 className="h-3.5 w-3.5" />
                  {emailCheckMessage}
                </p>
              )}
            </div>

            <Input
              id="auth-phone"
              label="Phone number"
              type="tel"
              autoComplete="tel"
              placeholder="+91 98765 43210"
              value={phone}
              onChange={(e) => setPhone(e.target.value)}
              required
            />
          </>
        ) : (
          <Input
            id="login-identifier"
            label="Email ID or Phone number"
            type="text"
            autoComplete="username"
            placeholder="you@example.com or +91 98765 43210"
            value={loginIdentifier}
            onChange={(e) => setLoginIdentifier(e.target.value)}
            required
          />
        )}

        <PasswordInput
          id="auth-password"
          label={isCreate ? 'Set password' : 'Password'}
          autoComplete={isCreate ? 'new-password' : 'current-password'}
          placeholder={isCreate ? 'At least 6 characters' : 'Enter your password'}
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          hint={
            isCreate
              ? 'We verify your email address and send a welcome confirmation.'
              : undefined
          }
          headerAction={
            !isCreate ? (
              <button
                type="button"
                onClick={() => switchMode('forgot')}
                className="text-xs font-medium text-teal-700 hover:text-teal-800 dark:text-teal-400 cursor-pointer"
              >
                Forgot password?
              </button>
            ) : null
          }
        />

        {error && (
          <p className="rounded-xl bg-rose-50 px-3.5 py-2.5 text-sm font-medium text-rose-700 dark:bg-rose-950/60 dark:text-rose-300">
            {error}
          </p>
        )}

        <Button type="submit" size="lg" className="w-full" disabled={isSubmitting}>
          {isCreate ? <UserPlus className="h-4 w-4" /> : <LogIn className="h-4 w-4" />}
          {isSubmitting
            ? 'Please wait...'
            : isCreate
              ? 'Create Account & Go to Dashboard'
              : 'Login to Dashboard'}
        </Button>
      </form>
    </div>
  );
}
