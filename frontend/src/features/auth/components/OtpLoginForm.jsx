import { useEffect, useState } from 'react';
import { ArrowLeft, Mail, MessageSquare, ShieldCheck } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

import { useAuthStore } from '../../../app/authStore';
import { Button } from '../../../components/ui/Button';
import { Input } from '../../../components/ui/Input';
import { getApiErrorMessage } from '../../../utils/errors';
import { fetchMe, requestOtp, verifyOtp } from '../api/authApi';

export function OtpLoginForm() {
  const navigate = useNavigate();
  const { setSession, setProfiles } = useAuthStore();

  // Default channel is Email as requested, with "Send via SMS" option below.
  const [channel, setChannel] = useState('email');
  const [step, setStep] = useState('request'); // 'request' | 'verify'
  const [identifier, setIdentifier] = useState('');
  const [maskedIdentifier, setMaskedIdentifier] = useState('');
  const [otp, setOtp] = useState('');
  const [fullName, setFullName] = useState('');
  const [cooldown, setCooldown] = useState(0);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (cooldown <= 0) return undefined;
    const timer = setInterval(() => {
      setCooldown((prev) => Math.max(prev - 1, 0));
    }, 1000);
    return () => clearInterval(timer);
  }, [cooldown]);

  const isEmail = channel === 'email';

  function handleChannelToggle() {
    setChannel((prev) => (prev === 'email' ? 'sms' : 'email'));
    setIdentifier('');
    setOtp('');
    setError('');
  }

  async function handleRequestOtp(event) {
    event.preventDefault();
    setError('');
    setIsSubmitting(true);
    try {
      const data = await requestOtp({ channel, identifier });
      setMaskedIdentifier(data.masked_identifier);
      setCooldown(data.resend_cooldown_seconds || 60);
      setStep('verify');
    } catch (err) {
      setError(getApiErrorMessage(err));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleVerifyOtp(event) {
    event.preventDefault();
    setError('');
    setIsSubmitting(true);
    try {
      const authData = await verifyOtp({
        channel,
        identifier,
        otp: otp.trim(),
        fullName: fullName.trim() || undefined,
      });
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

  async function handleResend() {
    if (cooldown > 0 || isSubmitting) return;
    setError('');
    setIsSubmitting(true);
    try {
      const data = await requestOtp({ channel, identifier });
      setCooldown(data.resend_cooldown_seconds || 60);
    } catch (err) {
      setError(getApiErrorMessage(err));
    } finally {
      setIsSubmitting(false);
    }
  }

  if (step === 'verify') {
    return (
      <form onSubmit={handleVerifyOtp} className="space-y-4">
        <div className="rounded-xl bg-teal-50 p-3.5 text-sm text-teal-900">
          We sent a 6-digit verification code via{' '}
          <span className="font-semibold uppercase">{channel}</span> to{' '}
          <span className="font-semibold">{maskedIdentifier || identifier}</span>.
        </div>

        <Input
          id="otp-code"
          label="6-digit verification code"
          inputMode="numeric"
          autoComplete="one-time-code"
          maxLength={6}
          placeholder="123456"
          value={otp}
          onChange={(e) => setOtp(e.target.value.replace(/\D/g, ''))}
          required
        />

        <Input
          id="full-name"
          label="Full name (for new accounts)"
          type="text"
          autoComplete="name"
          placeholder="e.g., Alex Morgan"
          value={fullName}
          onChange={(e) => setFullName(e.target.value)}
          hint="Optional if you already have a CareBuddy account."
        />

        {error && (
          <p className="rounded-xl bg-rose-50 px-3.5 py-2.5 text-sm font-medium text-rose-700">
            {error}
          </p>
        )}

        <Button
          type="submit"
          size="lg"
          className="w-full"
          disabled={isSubmitting || otp.length !== 6}
        >
          <ShieldCheck className="h-4 w-4" />
          {isSubmitting ? 'Verifying...' : 'Verify & Sign In'}
        </Button>

        <div className="flex items-center justify-between pt-1 text-sm">
          <button
            type="button"
            onClick={() => {
              setStep('request');
              setOtp('');
              setError('');
            }}
            className="inline-flex items-center gap-1.5 font-medium text-slate-600 hover:text-slate-900 cursor-pointer"
          >
            <ArrowLeft className="h-4 w-4" />
            Change {isEmail ? 'email' : 'number'}
          </button>

          <button
            type="button"
            disabled={cooldown > 0 || isSubmitting}
            onClick={handleResend}
            className="font-medium text-teal-700 hover:text-teal-800 disabled:text-slate-400 cursor-pointer disabled:cursor-not-allowed"
          >
            {cooldown > 0 ? `Resend in ${cooldown}s` : 'Resend code'}
          </button>
        </div>
      </form>
    );
  }

  return (
    <form onSubmit={handleRequestOtp} className="space-y-4">
      <Input
        id="otp-identifier"
        label={isEmail ? 'Email address' : 'Mobile number'}
        type={isEmail ? 'email' : 'tel'}
        autoComplete={isEmail ? 'email' : 'tel'}
        placeholder={isEmail ? 'you@example.com' : '+1 415 555 2671'}
        value={identifier}
        onChange={(e) => setIdentifier(e.target.value)}
        hint={
          isEmail
            ? 'We will send a one-time passcode to your email.'
            : 'Include your country code (e.g., +1 or +91).'
        }
        required
      />

      {error && (
        <p className="rounded-xl bg-rose-50 px-3.5 py-2.5 text-sm font-medium text-rose-700">
          {error}
        </p>
      )}

      <Button type="submit" size="lg" className="w-full" disabled={isSubmitting || !identifier}>
        {isEmail ? <Mail className="h-4 w-4" /> : <MessageSquare className="h-4 w-4" />}
        {isSubmitting
          ? 'Sending code...'
          : isEmail
            ? 'Continue with Email OTP'
            : 'Continue with SMS OTP'}
      </Button>

      <div className="relative py-1">
        <div className="absolute inset-0 flex items-center" aria-hidden="true">
          <div className="w-full border-t border-slate-200" />
        </div>
        <div className="relative flex justify-center text-xs uppercase tracking-wider">
          <span className="bg-white px-2.5 text-slate-400">or</span>
        </div>
      </div>

      <Button
        type="button"
        variant="outline"
        size="md"
        className="w-full"
        onClick={handleChannelToggle}
      >
        {isEmail ? (
          <>
            <MessageSquare className="h-4 w-4 text-teal-600" />
            Send via SMS
          </>
        ) : (
          <>
            <Mail className="h-4 w-4 text-teal-600" />
            Send via Email instead
          </>
        )}
      </Button>
    </form>
  );
}
