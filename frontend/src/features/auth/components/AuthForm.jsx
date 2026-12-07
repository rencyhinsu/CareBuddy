import { useState } from 'react';
import { Eye, EyeOff, LogIn, UserPlus } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

import { useAuthStore } from '../../../app/authStore';
import { Button } from '../../../components/ui/Button';
import { Input } from '../../../components/ui/Input';
import { cn } from '../../../utils/cn';
import { loginLocalUser, registerLocalUser } from '../api/localAuth';

export function AuthForm() {
  const navigate = useNavigate();
  const { setSession, setProfiles } = useAuthStore();

  const [mode, setMode] = useState('signin'); // 'signin' | 'login'
  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [phone, setPhone] = useState('');
  const [loginIdentifier, setLoginIdentifier] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState('');

  const isSignIn = mode === 'signin';

  function switchMode(nextMode) {
    setMode(nextMode);
    setPassword('');
    setError('');
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setError('');
    setIsSubmitting(true);

    try {
      const session = isSignIn
        ? await registerLocalUser({ fullName, email, phone, password })
        : await loginLocalUser({ identifier: loginIdentifier, password });

      setSession({
        accessToken: 'local-session',
        user: session.user,
      });
      setProfiles(session.profiles);
      navigate('/', { replace: true });
    } catch (err) {
      setError(err?.message || 'Unable to authenticate. Please check your details.');
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <div className="space-y-5">
      <div
        role="tablist"
        aria-label="Authentication mode"
        className="grid grid-cols-2 gap-1.5 rounded-xl bg-slate-100 p-1"
      >
        <button
          type="button"
          role="tab"
          aria-selected={isSignIn}
          onClick={() => switchMode('signin')}
          className={cn(
            'rounded-lg py-2 text-sm font-semibold transition-all cursor-pointer',
            isSignIn
              ? 'bg-white text-teal-700 shadow-xs'
              : 'text-slate-600 hover:text-slate-900',
          )}
        >
          Sign In
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={!isSignIn}
          onClick={() => switchMode('login')}
          className={cn(
            'rounded-lg py-2 text-sm font-semibold transition-all cursor-pointer',
            !isSignIn
              ? 'bg-white text-teal-700 shadow-xs'
              : 'text-slate-600 hover:text-slate-900',
          )}
        >
          Login
        </button>
      </div>

      <form onSubmit={handleSubmit} className="space-y-4">
        {isSignIn ? (
          <>
            <Input
              id="auth-full-name"
              label="Full name"
              type="text"
              autoComplete="name"
              placeholder="e.g., Alex Morgan"
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              required
            />

            <Input
              id="auth-email"
              label="Email ID"
              type="email"
              autoComplete="email"
              placeholder="you@example.com"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />

            <Input
              id="auth-phone"
              label="Phone number"
              type="tel"
              autoComplete="tel"
              placeholder="+1 415 555 2671"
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
            placeholder="you@example.com or +1 415 555 2671"
            value={loginIdentifier}
            onChange={(e) => setLoginIdentifier(e.target.value)}
            required
          />
        )}

        <div className="space-y-1.5">
          <label htmlFor="auth-password" className="block text-sm font-medium text-slate-700">
            {isSignIn ? 'Set password' : 'Password'}
          </label>
          <div className="relative">
            <input
              id="auth-password"
              type={showPassword ? 'text' : 'password'}
              autoComplete={isSignIn ? 'new-password' : 'current-password'}
              minLength={6}
              placeholder={isSignIn ? 'At least 6 characters' : 'Enter your password'}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              className="block w-full min-h-11 rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 pr-11 text-sm text-slate-900 placeholder:text-slate-400 shadow-xs transition-colors focus:border-teal-600 focus:outline-none focus:ring-2 focus:ring-teal-100"
            />
            <button
              type="button"
              onClick={() => setShowPassword((prev) => !prev)}
              aria-label={showPassword ? 'Hide password' : 'Show password'}
              className="absolute inset-y-0 right-0 flex items-center px-3 text-slate-400 hover:text-slate-700 cursor-pointer"
            >
              {showPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
            </button>
          </div>
          {isSignIn && (
            <p className="text-xs text-slate-500">
              Your details are saved locally on this device for quick login.
            </p>
          )}
        </div>

        {error && (
          <p className="rounded-xl bg-rose-50 px-3.5 py-2.5 text-sm font-medium text-rose-700">
            {error}
          </p>
        )}

        <Button type="submit" size="lg" className="w-full" disabled={isSubmitting}>
          {isSignIn ? <UserPlus className="h-4 w-4" /> : <LogIn className="h-4 w-4" />}
          {isSubmitting
            ? 'Please wait...'
            : isSignIn
              ? 'Sign In & Go to Dashboard'
              : 'Login to Dashboard'}
        </Button>
      </form>
    </div>
  );
}
