import { useEffect, useState } from "react";
import { useRouter } from 'next/router';
import { useSupabaseSession } from '../lib/useSupabaseSession';
import { getSupabaseClient } from '../lib/supabaseClient';

export default function Page() {
  const router = useRouter();
  const { session, loading } = useSupabaseSession();
  const [signInError, setSignInError] = useState('');

  useEffect(() => {
    if (!loading && session) {
      router.replace('/product');
    }
  }, [loading, router, session]);

  async function handleGoogleSignIn() {
    setSignInError('');

    const supabase = getSupabaseClient();
    if (!supabase) {
      setSignInError('Missing Supabase environment variables. Add NEXT_PUBLIC_SUPABASE_URL and NEXT_PUBLIC_SUPABASE_ANON_KEY.');
      return;
    }

    const redirectTo = typeof window !== 'undefined'
      ? `${window.location.origin}/sign-in`
      : '/sign-in';

    const { error } = await supabase.auth.signInWithOAuth({
      provider: 'google',
      options: {
        redirectTo,
      },
    });

    if (error) {
      setSignInError(error.message);
    }
  }

  if (loading) {
    return <div className="min-h-screen flex items-center justify-center">Loading sign-in...</div>;
  }

  return (
    <main className="min-h-screen flex items-center justify-center bg-gradient-to-br from-gray-50 to-gray-100 dark:from-gray-900 dark:to-gray-800 px-4">
      <div className="w-full max-w-md rounded-2xl bg-white dark:bg-gray-900 p-8 shadow-xl border border-gray-200 dark:border-gray-700">
        <h1 className="text-3xl font-bold text-gray-900 dark:text-gray-100">Sign in to SaaS</h1>
        <p className="mt-2 text-sm text-gray-600 dark:text-gray-400">Use Google to continue to the consultation assistant.</p>

        <button
          onClick={handleGoogleSignIn}
          className="mt-8 w-full rounded-xl bg-blue-600 px-4 py-3 font-semibold text-white hover:bg-blue-700"
        >
          Sign in with Google
        </button>

        {signInError && (
          <p className="mt-4 text-sm text-red-600 dark:text-red-400">{signInError}</p>
        )}
      </div>
    </main>
  );
}