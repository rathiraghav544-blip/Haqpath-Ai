
import './App.css'
import './scheme-explorer-overrides.css'
import { useState } from 'react'
import SchemeExplorer from './SchemeExplorer'
import DocumentAssistant from './DocumentAssistant'

function App() {
  const [showNavBrand, setShowNavBrand] = useState(false)
  const [showFooterBrand, setShowFooterBrand] = useState(false)
  const [language, setLanguage] = useState('English')

  return (
    <div className="app">
      <nav className="navbar">
        <div className="brand-wrapper">
          <button
            className="logo"
            type="button"
            onClick={() => setShowNavBrand(!showNavBrand)}
          >
            <img
              src="/suvidha-emblem.png"
              alt="Suvidha"
              className="logo-icon"
            />
            <span className="logo-name">Suvidha</span>
          </button>

          {showNavBrand && (
            <div className="brand-popup">
              <img src="/suvidha-emblem.png" alt="Suvidha Emblem" />
              <h2>SUVIDHA</h2>
              <p>Your Rights. Your Opportunities.</p>
              <span>ज्ञान • अवसर • सशक्तिकरण</span>
            </div>
          )}
        </div>

        <div className="nav-links">
          <a href="#home">Home</a>
          <a href="#explore">Explore</a>
          <a href="#about">About us</a>
        </div>

        <a
          href="#explore"
          className="nav-button"
          onClick={() =>
            document.getElementById('explore')?.scrollIntoView({
              behavior: 'smooth'
            })
          }
        >
          Get started ↗
        </a>
      </nav>

      <main>
        <section className="hero" id="home">
          <div className="hero-content">
            <span className="eyebrow">
              YOUR RIGHTS. YOUR OPPORTUNITIES.
            </span>

            <h1>
              The opportunities<br />
              you deserve,<br />
              <span>within your reach.</span>
            </h1>

            <div className="hero-tagline">
              <span>Discover</span> · <span>Understand</span> · <span>Move Forward</span>
            </div>

            <p>
              Your one place for government schemes, scholarships and
              AI-powered document assistance. Find the guidance you need
              and take your next step with confidence.
            </p>

            <div className="hero-actions">
              <a href="#explore" className="primary-button">
                Explore opportunities →
              </a>
              <a href="#my-documents" className="secondary-button">
                Ask Suvidha AI →
              </a>
            </div>

            <div className="trust-line">
              ✦ Simple guidance &nbsp; ✦ Verified sources &nbsp; ✦ Made for everyone
            </div>
          </div>

          <div className="hero-visual">
            <div className="visual-circle" />

            <div className="visual-card main-card">
              <div className="card-icon">✥</div>
              <span className="card-label">
                ONE PLATFORM. MANY POSSIBILITIES.
              </span>

              <h3>Everything you need, in one place.</h3>
              <p>Find the right information. Understand your options.</p>

              <div className="card-line" />

              <div className="hero-feature">
                <span>01</span>
                <div>
                  <strong>Government Schemes</strong>
                  <small>Discover benefits you may qualify for</small>
                </div>
              </div>

              <div className="hero-feature">
                <span>02</span>
                <div>
                  <strong>Scholarships</strong>
                  <small>Explore educational opportunities</small>
                </div>
              </div>

              <div className="hero-feature">
                <span>03</span>
                <div>
                  <strong>AI Document Assistant</strong>
                  <small>Understand your PDFs with AI</small>
                </div>
              </div>
            </div>

            <div className="floating-card">
              <span>✦</span>
              <div>
                <strong>Knowledge. Access. Opportunity.</strong>
                <small>Everything starts with awareness.</small>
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
                Discover financial assistance and scholarships for your education.
              </p>
              <a href="#scheme-explorer">Explore scholarships →</a>
            </div>

            <div className="category-card">
              <div className="category-icon">🏛️</div>
              <h3>Government schemes</h3>
              <p>
                Understand public welfare schemes, benefits and eligibility.
              </p>
              <a href="#scheme-explorer">Explore schemes →</a>
            </div>

            <div className="category-card">
              <div className="category-icon">📋</div>
              <h3>Eligibility guide</h3>
              <p>
                Understand requirements and documents before applying.
              </p>
              <a href="#scheme-explorer">Check eligibility →</a>
            </div>
          </div>
        </section>

        <section className="assistant-section" id="assistant">
          <span className="eyebrow">MEET YOUR AI GUIDE</span>
          <h2>Not sure where to start?</h2>
          <p>
            Ask Suvidha AI in simple language. Get guidance about
            opportunities that may match your needs.
          </p>

          <a className="chat-preview" href="#my-documents">
            <span className="chat-icon">✦</span>
            <div>
              <strong>Suvidha AI</strong>
              <small>How can I help you today?</small>
            </div>
            <span className="chat-arrow">→</span>
          </a>
        </section>

        <DocumentAssistant
          language={language}
          setLanguage={setLanguage}
        />

        <SchemeExplorer language={language} />
      </main>

      <footer id="about">
        <div className="brand-wrapper">
          <button
            className="logo"
            type="button"
            onClick={() => setShowFooterBrand(!showFooterBrand)}
          >
            <img
              src="/suvidha-emblem.png"
              alt="Suvidha"
              className="logo-icon"
            />
            <span className="logo-name">Suvidha</span>
          </button>

          {showFooterBrand && (
            <div className="brand-popup">
              <img src="/suvidha-emblem.png" alt="Suvidha Emblem" />
              <h2>SUVIDHA</h2>
              <p>Your Rights. Your Opportunities.</p>
              <span>ज्ञान • अवसर • सशक्तिकरण</span>
            </div>
          )}
        </div>

        <p>Making opportunities easier to discover.</p>
        <small>© 2026 Suvidha AI. Built for impact.</small>
      </footer>
    </div>
  )
}

export default App
