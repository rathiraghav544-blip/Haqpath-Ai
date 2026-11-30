
import './App.css'
import SchemeExplorer from './SchemeExplorer'
import DocumentAssistant from './DocumentAssistant'

function App() {
  return (
    <div className="app">
      <nav className="navbar">
        <div className="logo">
          <span className="logo-icon">H</span>
          <span>HaqPath</span>
        </div>

        <div className="nav-links">
          <a href="#home">Home</a>
          <a href="#explore">Explore schemes</a>
          <a href="#about">About us</a>
        </div>

        <button className="nav-button">Get started ↗</button>
      </nav>

      <main>
        <section className="hero" id="home">
          <div className="hero-content">
            <span className="eyebrow">
              YOUR RIGHTS. YOUR OPPORTUNITIES.
            </span>

            <h1>
              The opportunities
              <br />
              you deserve,
              <br />
              <span>within your reach.</span>
            </h1>

            <p>
              Discover scholarships and government schemes
              designed for you. Understand your eligibility
              and take your next step with confidence.
            </p>

            <div className="hero-actions">
              <a href="#explore" className="primary-button">
                Explore opportunities →
              </a>
              <a href="#assistant" className="secondary-button">
                Ask HaqPath AI
              </a>
            </div>

            <div className="trust-line">
              ✦ Simple guidance &nbsp; ✦ Verified sources
              &nbsp; ✦ Made for everyone
            </div>
          </div>

          <div className="hero-visual">
            <div className="visual-circle"></div>
            <div className="visual-card main-card">
              <div className="card-icon">🎓</div>
              <span className="card-label">YOUR NEXT OPPORTUNITY</span>
              <h3>Education opens doors.</h3>
              <p>Find support for your ambitions.</p>
              <div className="card-line"></div>
              <span className="card-bottom">Explore scholarships ↗</span>
            </div>

            <div className="floating-card">
              <span>✦</span>
              <div>
                <strong>Know your rights</strong>
                <small>Find what you are eligible for</small>
              </div>
            </div>
          </div>
        </section>

        <section className="explore-section" id="explore">
          <div className="section-heading">
            <span className="eyebrow">EXPLORE POSSIBILITIES</span>
            <h2>Where would you like to begin?</h2>
            <p>Find the right support for your journey.</p>
          </div>

          <div className="category-grid">
            <div className="category-card">
              <div className="category-icon">🎓</div>
              <h3>Scholarships</h3>
              <p>
                Discover financial assistance and
                scholarships for your education.
              </p>
              <a href="#assistant">Explore scholarships →</a>
            </div>

            <div className="category-card">
              <div className="category-icon">🏛️</div>
              <h3>Government schemes</h3>
              <p>
                Understand public welfare schemes,
                benefits and eligibility.
              </p>
              <a href="#assistant">Explore schemes →</a>
            </div>

            <div className="category-card">
              <div className="category-icon">📋</div>
              <h3>Eligibility guide</h3>
              <p>
                Understand requirements and documents
                before applying.
              </p>
              <a href="#assistant">Check eligibility →</a>
            </div>
          </div>
        </section>

        <section className="assistant-section" id="assistant">
          <span className="eyebrow">MEET YOUR AI GUIDE</span>
          <h2>Not sure where to start?</h2>
          <p>
            Ask HaqPath in simple language.
            Get guidance about opportunities that
            may match your needs.
          </p>

          <div className="chat-preview">
            <span className="chat-icon">✦</span>
            <div>
              <strong>HaqPath AI</strong>
              <small>How can I help you today?</small>
            </div>
            <span className="chat-arrow">→</span>
          </div>
        </section>
        <DocumentAssistant />
        <SchemeExplorer />
      </main>

      <footer id="about">
        <div className="logo">
          <span className="logo-icon">H</span>
          <span>HaqPath</span>
        </div>
        <p>Making opportunities easier to discover.</p>
        <small>© 2026 HaqPath AI. Built for impact.</small>
      </footer>
    </div>
  )
}

export default App
