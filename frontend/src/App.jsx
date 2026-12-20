import { useState } from "react";
import axios from "axios";

import {
  CloudFog,
  TrainFront,
  MapPin,
  CalendarDays,
  ArrowRight,
  ShieldCheck,
  Clock,
  Cloud,
  Navigation,
  ArrowDown,
  AlertTriangle
} from "lucide-react";

import "./App.css";

const API_URL = "http://127.0.0.1:5000";

function App() {
  const [train, setTrain] = useState("");
  const [source, setSource] = useState("");
  const [destination, setDestination] = useState("");
  const [date, setDate] = useState("");

  const [highRiskDemo, setHighRiskDemo] = useState(false);

  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [arrivalTime, setArrivalTime] = useState("10:00");
  const [departureTime, setDepartureTime] = useState("11:30");
  const [predictedDelay, setPredictedDelay] = useState("56.42");
  const [minimumTransfer, setMinimumTransfer] = useState("30");

  const [connectionResult, setConnectionResult] = useState(null);
  const [connectionLoading, setConnectionLoading] = useState(false);
  const [connectionError, setConnectionError] = useState("");

  // Predict train delay
  const predictJourney = async (e) => {
    e.preventDefault();

    if (!train || !source || !destination || !date) {
      setError("Please fill in all journey details.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);
    setConnectionResult(null);

    try {
      const response = await axios.post(
        `${API_URL}/predict`,
        {
          train_number: train,
          from_station: source,
          to_station: destination,
          journey_date: date,
          demo_mode: highRiskDemo ? "HIGH" : "NORMAL"
        }
      );

      setResult(response.data);

      setPredictedDelay(
        String(response.data.predicted_delay_minutes)
      );

    } catch (err) {
      setError(
        err.response?.data?.error ||
        "Unable to connect to FogMode backend."
      );
    } finally {
      setLoading(false);
    }
  };

  // Check connecting train risk
  const checkConnection = async (e) => {
    e.preventDefault();

    setConnectionLoading(true);
    setConnectionError("");
    setConnectionResult(null);

    try {
      const response = await axios.post(
        `${API_URL}/connection-risk`,
        {
          arrival_time: arrivalTime,
          departure_time: departureTime,
          predicted_delay: Number(predictedDelay),
          minimum_transfer: Number(minimumTransfer)
        }
      );

      setConnectionResult(response.data);

    } catch (err) {
      setConnectionError(
        err.response?.data?.error ||
        "Unable to check connection. Please check the backend."
      );
    } finally {
      setConnectionLoading(false);
    }
  };

  return (
    <div className="app">

      {/* NAVBAR */}
      <nav className="navbar">
        <h2>
          <CloudFog size={30} />
          FogMode
        </h2>

        <span>SMART RAILWAY PROTECTION</span>
      </nav>

      <main>

        {/* HERO SECTION */}
        <section className="hero">

          <div className="hero-text">

            <span className="tag">
              WINTER TRAVEL INTELLIGENCE
            </span>

            <h1>
              Don't let fog
              <br />
              <span>derail your journey.</span>
            </h1>

            <p>
              Predict railway delays, protect your connections
              and discover alternative routes before leaving home.
            </p>

            <div className="hero-points">
              <span>
                <ShieldCheck size={18} />
                Smarter travel decisions
              </span>

              <span>
                <Clock size={18} />
                Early delay warnings
              </span>
            </div>

          </div>

          {/* JOURNEY FORM */}
          <div className="journey-card">

            <div className="card-heading">

              <div>
                <span className="small-label">
                  TRAVEL PLANNER
                </span>

                <h2>Plan your journey</h2>

                <p>
                  Enter your railway journey details.
                </p>
              </div>

              <TrainFront size={30} />

            </div>

            <form onSubmit={predictJourney}>

              <label>Train Number</label>

              <input
                type="text"
                placeholder="Example: 12002"
                value={train}
                onChange={(e) => setTrain(e.target.value)}
                required
              />

              <div className="station-row">

                <div>
                  <label>From Station</label>

                  <input
                    type="text"
                    placeholder="Delhi"
                    value={source}
                    onChange={(e) => setSource(e.target.value)}
                    required
                  />
                </div>

                <div>
                  <label>To Station</label>

                  <input
                    type="text"
                    placeholder="Kanpur"
                    value={destination}
                    onChange={(e) => setDestination(e.target.value)}
                    required
                  />
                </div>

              </div>

              <label>Journey Date</label>

              <input
                type="date"
                value={date}
                onChange={(e) => setDate(e.target.value)}
                required
              />

              {/* HIGH RISK DEMO OPTION */}
              <label
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: "10px",
                  marginTop: "15px",
                  cursor: "pointer"
                }}
              >
                <input
                  type="checkbox"
                  checked={highRiskDemo}
                  onChange={(e) => setHighRiskDemo(e.target.checked)}
                  style={{
                    width: "18px",
                    height: "18px",
                    cursor: "pointer"
                  }}
                />

                Enable HIGH-RISK DEMO
              </label>

              {highRiskDemo && (
                <p style={{ fontSize: "12px", color: "#d97706" }}>
                  Synthetic demonstration event: 220-minute delay.
                  Not a live railway forecast.
                </p>
              )}

              <button type="submit" disabled={loading}>
                {loading
                  ? "Analyzing Journey..."
                  : "Predict My Journey"}

                {!loading && <ArrowRight size={18} />}
              </button>

            </form>

            {/* DELAY RESULT */}
            {result && (
              <div className="result">

                {result.risk === "HIGH"
                  ? <AlertTriangle size={24} />
                  : <ShieldCheck size={24} />
                }

                <div>
                  <strong>
                    {result.demo_mode
                      ? "HIGH-RISK DEMO Analysis Complete!"
                      : "Journey Analysis Complete!"}
                  </strong>

                  <p>
                    Train: {result.train_number}
                  </p>

                  <p>
                    Route: {result.from_station} → {result.to_station}
                  </p>

                  <p>
                    Estimated delay:{" "}
                    {result.predicted_delay_minutes} minutes
                  </p>

                  <p>
                    Risk level: {result.risk}
                  </p>

                  <p>
                    AWS status: {result.aws_status}
                  </p>

                  <small>
                    {result.message}
                  </small>
                </div>

              </div>
            )}

            {error && (
              <p className="error">{error}</p>
            )}

          </div>

        </section>

        {/* CONNECTION SAFETY CHECKER */}
        <section
          className="connection-section"
          id="connection-checker"
        >

          <div className="connection-card">

            <div className="card-heading">

              <div>
                <span className="small-label">
                  SMART CONNECTION PROTECTION
                </span>

                <h2>Connection Safety Checker</h2>

                <p>
                  Find out whether your delay could affect
                  your connecting train.
                </p>
              </div>

              <Navigation size={32} />

            </div>

            <form onSubmit={checkConnection}>

              <label>First Train Arrival</label>

              <input
                type="time"
                value={arrivalTime}
                onChange={(e) => setArrivalTime(e.target.value)}
                required
              />

              <label>Connecting Train Departure</label>

              <input
                type="time"
                value={departureTime}
                onChange={(e) => setDepartureTime(e.target.value)}
                required
              />

              <label>Predicted Delay (minutes)</label>

              <input
                type="number"
                min="0"
                max="1440"
                step="0.01"
                value={predictedDelay}
                onChange={(e) => setPredictedDelay(e.target.value)}
                required
              />

              <label>Minimum Transfer Time (minutes)</label>

              <input
                type="number"
                min="0"
                max="240"
                value={minimumTransfer}
                onChange={(e) => setMinimumTransfer(e.target.value)}
                required
              />

              <button
                type="submit"
                disabled={connectionLoading}
              >
                {connectionLoading
                  ? "Checking Connection..."
                  : "Check My Connection"}

                {!connectionLoading && (
                  <ArrowRight size={18} />
                )}
              </button>

            </form>

            {/* CONNECTION RESULT */}
            {connectionResult && (

              <div className="result">

                {connectionResult.connection_status === "AT_RISK"
                  ? <AlertTriangle size={26} />
                  : <ShieldCheck size={26} />
                }

                <div>

                  <strong>
                    {connectionResult.connection_status === "AT_RISK"
                      ? "Connection At Risk!"
                      : "Connection Likely Safe"}
                  </strong>

                  <p>
                    Scheduled transfer:{" "}
                    {connectionResult.scheduled_transfer_minutes} minutes
                  </p>

                  <p>
                    Predicted delay:{" "}
                    {connectionResult.predicted_delay_minutes} minutes
                  </p>

                  <p>
                    Remaining transfer time:{" "}
                    {connectionResult.remaining_transfer_minutes} minutes
                  </p>

                  <p>
                    Required transfer time:{" "}
                    {connectionResult.minimum_transfer_minutes} minutes
                  </p>

                  <small>
                    {connectionResult.recommendation}
                  </small>

                </div>

              </div>

            )}

            {connectionError && (
              <p className="error">
                {connectionError}
              </p>
            )}

          </div>

        </section>

        {/* FEATURE CARDS */}
        <section className="features">

          <div className="feature">
            <CloudFog size={30} />
            <h3>Fog Prediction</h3>
            <p>Analyze weather and visibility conditions.</p>
          </div>

          <div className="feature">
            <TrainFront size={30} />
            <h3>Delay Prediction</h3>
            <p>Estimate train delays using machine learning.</p>
          </div>

          <a
            href="#connection-checker"
            className="feature"
            style={{
              textDecoration: "none",
              color: "inherit",
              cursor: "pointer"
            }}
          >
            <Navigation size={30} />
            <h3>Connection Safety</h3>
            <p>
              Click here to check potentially missed railway connections.
            </p>
            <ArrowDown size={18} />
          </a>

        </section>

        {/* INFO STRIP */}
        <section className="info-strip">

          <div>
            <Cloud size={22} />
            <span>Weather-aware travel planning</span>
          </div>

          <div>
            <MapPin size={22} />
            <span>Journey risk monitoring</span>
          </div>

          <div>
            <CalendarDays size={22} />
            <span>Plan ahead with confidence</span>
          </div>

        </section>

      </main>

      <footer>
        FogMode © 2026 | Travel smarter, travel safer.
      </footer>

    </div>
  );
}

export default App;