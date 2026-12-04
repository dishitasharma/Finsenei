
import { useState, type FormEvent } from "react";
import { Eye, EyeOff, TrendingUp, LockKeyhole, ArrowRight } from "lucide-react";
import { login } from "../services/api";
import "./Login.css";

interface LoginProps {
  onLoginSuccess: () => void;
}

function Login({ onLoginSuccess }: LoginProps) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setLoading(true);

    try {
      await login(username, password);
      onLoginSuccess();
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Something went wrong."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="login-page">
      <div className="login-decoration decoration-one" />
      <div className="login-decoration decoration-two" />

      <div className="login-brand">
        <div className="login-brand-icon">
          <TrendingUp size={23} />
        </div>
        <span>Fin<span className="brand-highlight">Sensei</span></span>
      </div>

      <main className="login-card">
        <div className="login-icon">
          <LockKeyhole size={23} />
        </div>

        <p className="login-eyebrow">WELCOME BACK</p>
        <h1>Take control of your finances.</h1>
        <p className="login-description">
          Sign in to access your personal financial intelligence dashboard.
        </p>

        <form onSubmit={handleSubmit}>
          <label htmlFor="username">Username</label>
          <input
            id="username"
            type="text"
            placeholder="Enter your username"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            required
            autoComplete="username"
          />

          <label htmlFor="password">Password</label>
          <div className="password-field">
            <input
              id="password"
              type={showPassword ? "text" : "password"}
              placeholder="Enter your password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              autoComplete="current-password"
            />
            <button
              type="button"
              className="password-toggle"
              onClick={() => setShowPassword(!showPassword)}
              aria-label={showPassword ? "Hide password" : "Show password"}
            >
              {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
            </button>
          </div>

          {error && <div className="login-error">{error}</div>}

          <button className="login-submit" type="submit" disabled={loading}>
            {loading ? "Signing in..." : "Sign in to FinSensei"}
            {!loading && <ArrowRight size={18} />}
          </button>
        </form>

        <div className="login-footer">
          <LockKeyhole size={13} />
          Your financial data is protected with secure authentication.
        </div>
      </main>

      <p className="login-copyright">
        © 2026 FinSensei. Personal Finance Intelligence.
      </p>
    </div>
  );
}

export default Login;
