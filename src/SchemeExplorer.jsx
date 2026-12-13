
import { useState } from 'react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
const API_URL = "https://haqpath-ai-backend.onrender.com";

function SchemeExplorer() {
  const [profile, setProfile] = useState({
  age: '',
  state: '',
  area: '',
  occupation: '',
  income: '',
  category: ''
})

  const [submitted, setSubmitted] = useState(false)
  const [schemes, setSchemes] = useState([])
  const [answer, setAnswer] = useState('')
const [sources, setSources] = useState([])
const [followUpQuestions, setFollowUpQuestions] = useState([])
const [followUpAnswers, setFollowUpAnswers] = useState({})
const [loading, setLoading] = useState(false)
const [error, setError] = useState('')

  function handleChange(event) {
    setProfile({
      ...profile,
      [event.target.name]: event.target.value
    })
    setSubmitted(false)
  }

 async function handleSubmit(event) {
  event.preventDefault()

  setLoading(true)
  setError('')
  setSchemes([])
  setSubmitted(false)

  try {
   const response = await fetch(
  `${API_URL}/haqpath/find-schemes`,
  {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
  ...profile,
  ...followUpAnswers,
  age: Number(profile.age)
})
    })

    if (!response.ok) {
      throw new Error('Unable to check eligibility.')
    }

    const data = await response.json()
    setAnswer(data.answer || '')
    setSources(data.sources || [])
    setFollowUpQuestions(data.follow_up_questions || [])

    setSchemes(data.results || [])
    setSubmitted(true)
  } catch (err) {
    setError(err.message || 'Unable to check eligibility.')
  } finally {
    setLoading(false)
  }
}

  return (
    <section className="documents-section" id="scheme-explorer">
      <div className="documents-heading">
        <span className="eyebrow">DISCOVER YOUR OPPORTUNITIES</span>
        <h2>Government Scheme Explorer</h2>
        <p>
          Find government schemes and benefits that may match your profile.
        </p>
      </div>

      <div className="document-panel scheme-panel">
        <form onSubmit={handleSubmit}>
          <h3>Tell us about yourself</h3>
          <div className="form-section-heading">
  <span>01</span>
  <h4>Personal Information</h4>
</div>
          <p>These details help us identify potentially relevant schemes.</p>

          <label>Age</label>
          <input
            type="number"
            name="age"
            placeholder="Enter your age"
            min="1"
            max="120"
            value={profile.age}
            onChange={handleChange}
            required
          />

          <label>State / Union Territory</label>
          <input
            type="text"
            name="state"
            placeholder="e.g. Madhya Pradesh"
            value={profile.state}
            onChange={handleChange}
            required
          />
   <div className="form-section-heading">
  <span>02</span>
  <h4>Residence & Housing</h4>
</div>     
<label>Area of residence</label>
<select
  name="area"
  value={profile.area}
  onChange={handleChange}
  required
>
  <option value="">Select area</option>
  <option value="Urban">Urban</option>
  <option value="Rural">Rural</option>
</select>


          <label>Occupation</label>
          <select
            name="occupation"
            value={profile.occupation}
            onChange={handleChange}
            required
          >
            <option value="">Select occupation</option>
            <option value="Student">Student</option>
            <option value="Farmer">Farmer</option>
            <option value="Employed">Employed</option>
            <option value="Self-employed">Self-employed</option>
            <option value="Unemployed">Unemployed</option>
            <option value="Homemaker">Homemaker</option>
            <option value="Senior citizen">Senior citizen</option>
            <option value="Other">Other</option>
          </select>
<div className="form-section-heading">
  <span>03</span>
  <h4>Financial & Social Details</h4>
</div>
          
<label>Annual family income (₹)</label>
<input
  type="number"
  name="income"
  placeholder="Enter annual family income"
  min="0"
  step="1"
  value={profile.income}
  onChange={handleChange}
  required
/>

          <label>Social category (optional)</label>
          <select
            name="category"
            value={profile.category}
            onChange={handleChange}
          >
            <option value="">Prefer not to say</option>
            <option value="General">General</option>
            <option value="OBC">OBC</option>
            <option value="SC">SC</option>
            <option value="ST">ST</option>
            <option value="EWS">EWS</option>
          </select>


<div className="form-section-heading">
  <span>04</span>
  <h4>Scheme-specific Information</h4>
</div>

<label>Do you own a pucca house?</label>
<select name="owns_pucca_house" value={profile.owns_pucca_house} onChange={handleChange}>
  <option value="Not sure">Not sure</option>
  <option value="Yes">Yes</option>
  <option value="No">No</option>
</select>

<label>Have you received a housing benefit previously?</label>
<select name="previous_housing_benefit" value={profile.previous_housing_benefit} onChange={handleChange}>
  <option value="Not sure">Not sure</option>
  <option value="Yes">Yes</option>
  <option value="No">No</option>
</select>

<label>Does your family own cultivable agricultural land?</label>
<select name="has_cultivable_land" value={profile.has_cultivable_land} onChange={handleChange}>
  <option value="Not sure">Not sure</option>
  <option value="Yes">Yes</option>
  <option value="No">No</option>
</select>

<label>Is the land held by an institution?</label>
<select name="institutional_landholder" value={profile.institutional_landholder} onChange={handleChange}>
  <option value="Not sure">Not sure</option>
  <option value="Yes">Yes</option>
  <option value="No">No</option>
</select>

<label>Does any family member fall under PM-KISAN exclusion categories?</label>
<select name="family_has_exclusion_category" value={profile.family_has_exclusion_category} onChange={handleChange}>
  <option value="Not sure">Not sure</option>
  <option value="Yes">Yes</option>
  <option value="No">No</option>
</select>

<label>Are you confirmed as a PM-JAY beneficiary?</label>
<select name="pmjay_beneficiary_status" value={profile.pmjay_beneficiary_status} onChange={handleChange}>
  <option value="Not sure">Not sure</option>
  <option value="Yes">Yes</option>
  <option value="No">No</option>
</select>


          <button
  className="primary-button"
  type="submit"
  disabled={loading}
>
  {loading ? 'Finding schemes...' : 'Find relevant schemes →'}
</button>

          
{error && <p className="empty-message">{error}</p>}

{submitted && answer && (
  <div className="scheme-results">
    <h2>Recommended Government Schemes</h2>
<div className="scheme-answer">
  <ReactMarkdown remarkPlugins={[remarkGfm]}>
  {answer}
</ReactMarkdown>
</div>

{followUpQuestions.length > 0 && (
  <div className="scheme-followups">
    <h3>Additional information required</h3>

    {followUpQuestions.map((question) => (
      <div key={question.id}>
        <label>{question.question}</label>

        <select
          value={followUpAnswers[question.id] || ''}
          onChange={(e) =>
            setFollowUpAnswers({
              ...followUpAnswers,
              [question.id]: e.target.value
            })
          }
        >
          <option value="">Select an option</option>

          {question.options.map((option) => (
            <option key={option} value={option}>
              {option}
            </option>
          ))}
        </select>
      </div>
    ))}
  </div>
)}

  {sources.length > 0 && (
      <div className="scheme-sources">
        <h3>Official Sources</h3>

        {sources.map((source, index) => (
          <div key={index}>
            <p>{source.scheme_name}</p>
            <a
              href={source.source_url}
              target="_blank"
              rel="noopener noreferrer"
            >
              View Official Website
            </a>
          </div>
        ))}
      </div>
    )}
  </div>
)}
{submitted && schemes.length > 0 && (
  <div className="scheme-results">
    <div className="form-section-heading">
      <span>04</span>
      <h4>Matching Government Schemes</h4>
    </div>

    <p>
      We found {schemes.length} scheme assessment(s) based on your profile.
    </p>

    {schemes.map((scheme) => (
      <div className="scheme-result" key={scheme.scheme_id}>

        <span className="eyebrow">ELIGIBILITY ASSESSMENT</span>

        <h3>{scheme.scheme_name}</h3>

        <p>
          <strong>Status:</strong> {scheme.status}
        </p>

        <h4>Assessment details</h4>

        <ul>
          {scheme.reasons.map((reason, index) => (
            <li key={index}>{reason}</li>
          ))}
        </ul>

        <p className="eligibility-disclaimer">
          {scheme.disclaimer}
        </p>

        <a
          href={scheme.official_url}
          target="_blank"
          rel="noreferrer"
        >
          Visit official website →
        </a>

      </div>
    ))}
  </div>
)}

{submitted && schemes.length === 0 && (
  <div className="scheme-result">
    No matching schemes found in our current database.
  </div>
)}


        </form>
      </div>
    </section>
  )
}

export default SchemeExplorer
