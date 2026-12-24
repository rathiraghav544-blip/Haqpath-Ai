
import { useMemo, useState } from 'react'

const API_URL = (
  import.meta.env.VITE_API_URL ||
  'https://haqpath-ai-backend.onrender.com'
).replace(/\/$/, '')
const TEXT = {
  English: {
    eyebrow: 'DISCOVER YOUR OPPORTUNITIES',
    title: 'Government Scheme Explorer',
    intro: 'Share a few details to find government schemes that may fit your situation.',
    about: 'Tell us about yourself',
    personal: 'Personal information',
    age: 'Age',
    gender: 'Gender',
    genderSelect: 'Select gender',
    female: 'Female',
    male: 'Male',
    other: 'Other / Prefer not to say',
    state: 'State / Union Territory',
    statePlaceholder: 'e.g. Uttar Pradesh',
    area: 'Area of residence',
    selectArea: 'Select area',
    urban: 'Urban',
    rural: 'Rural',
    occupation: 'Occupation',
    selectOccupation: 'Select occupation',
    student: 'Student',
    farmer: 'Farmer',
    employed: 'Employed',
    selfEmployed: 'Self-employed',
    unemployed: 'Unemployed',
    homemaker: 'Homemaker',
    senior: 'Senior citizen',
    otherOccupation: 'Other',
    income: 'Annual family income (₹)',
    category: 'Social category (optional)',
    prefer: 'Prefer not to say',
    education: 'Education level',
    selectEducation: 'Select education level',
    school: 'School',
    undergraduate: 'Undergraduate',
    postgraduate: 'Postgraduate',
    diploma: 'Diploma',
    otherEducation: 'Other',
    course: 'Current class / course',
    coursePlaceholder: 'e.g. Class 10, B.Tech, B.Sc',
    pmjay: 'Do you already know that you are a PM-JAY beneficiary?',
    notSure: 'Not sure',
    yes: 'Yes',
    no: 'No',
    find: 'Find relevant schemes →',
    loading: 'Finding relevant schemes…',
    results: 'Your most relevant scheme',
    top: 'Best profile match',
    status: 'Eligibility assessment',
    benefits: 'What you may receive',
    reasons: 'Why this scheme appears',
    docs: 'Documents to keep ready',
    official: 'Official scheme details',
    apply: 'Open official application portal →',
    followups: 'A few more details can improve your eligibility check',
    update: 'Update my eligibility →',
    updating: 'Updating…',
    otherSchemes: 'Explore other relevant schemes',
    otherDescription: 'You can also explore these additional schemes.',
    view: 'View other schemes',
    hide: 'Hide other schemes',
    noResults: 'No configured scheme currently matches these answers. You can still check the official scheme directories.',
    error: 'We could not check schemes right now. Please try again.',
    disclaimer: 'This is an initial guidance check, not an approval or guarantee. Final eligibility is decided by the relevant government department and official records.',
    selectAnswer: 'Select an answer',
    answerHint: 'Answer the questions above before updating your eligibility.',
    noOther: 'No additional schemes found for this profile.'
  },
  Hindi: {
    eyebrow: 'APNE AVSAR JAANIYE',
    title: 'सरकारी योजना खोजें',
    intro: 'Apni kuch jaankari dein. Suvidha aapke liye upyogi sarkari yojanaon ko pehle dikhayega.',
    about: 'Apne baare mein batayein',
    personal: 'Vyaktigat jaankari',
    age: 'Umar',
    gender: 'Ling',
    genderSelect: 'Ling chunein',
    female: 'Mahila',
    male: 'Purush',
    other: 'Anya / Batana nahi chahte',
    state: 'Rajya / Kendra Shasit Pradesh',
    statePlaceholder: 'Jaise Uttar Pradesh',
    area: 'Rehne ka kshetra',
    selectArea: 'Kshetra chunein',
    urban: 'Shahri',
    rural: 'Gramin',
    occupation: 'Aapka kaam',
    selectOccupation: 'Kaam chunein',
    student: 'Vidyarthi',
    farmer: 'Kisaan',
    employed: 'Naukri karte hain',
    selfEmployed: 'Swayam rojgar',
    unemployed: 'Berozgar',
    homemaker: 'Grihini',
    senior: 'Varishth nagrik',
    otherOccupation: 'Anya',
    income: 'Parivaar ki saalana aay (₹)',
    category: 'Samajik varg (optional)',
    prefer: 'Batana nahi chahte',
    education: 'Shiksha ka star',
    selectEducation: 'Shiksha chunein',
    school: 'School',
    undergraduate: 'Graduation',
    postgraduate: 'Post-graduation',
    diploma: 'Diploma',
    otherEducation: 'Anya',
    course: 'Abhi ki kaksha / course',
    coursePlaceholder: 'Jaise Class 10, B.Tech, B.Sc',
    pmjay: 'Kya aapko pata hai ki aap PM-JAY labharthi hain?',
    notSure: 'Pata nahi',
    yes: 'Haan',
    no: 'Nahi',
    find: 'Yojana khojein →',
    loading: 'Yojana khoji ja rahi hain…',
    results: 'Aapke liye sabse upyogi yojana',
    top: 'Sabse behtar milan',
    status: 'Yogyata ki jaanch',
    benefits: 'Kya labh mil sakta hai',
    reasons: 'Yeh yojana kyun dikh rahi hai',
    docs: 'Taiyar rakhne wale dastavez',
    official: 'Sarkari yojana ki jaankari',
    apply: 'Sarkari application portal kholein →',
    followups: 'Yogyata ki behtar jaanch ke liye kuch aur jaankari chahiye',
    update: 'Yogyata dobara jaanchein →',
    updating: 'Dobara jaanch ho rahi hai…',
    otherSchemes: 'Doosri upyogi yojanaein dekhein',
    otherDescription: 'Aap in anya yojanaon ko bhi dekh sakte hain.',
    view: 'Baaki yojanaein dekhein',
    hide: 'Baaki yojanaein chhupayein',
    noResults: 'Aapke jawabon se abhi hamare database mein koi yojana match nahi hui. Aap official scheme directories bhi check kar sakte hain.',
    error: 'Abhi yojana check nahi ho paayi. Kripya dobara koshish karein.',
    disclaimer: 'Yeh sirf shuruaati jaankari hai, approval ya labh ki guarantee nahi. Antim eligibility sambandhit sarkari vibhag aur official records se tay hoti hai.',
    selectAnswer: 'Jawab chunein',
    answerHint: 'Yogyata dobara jaanchne se pehle upar diye gaye sawaalon ke jawab dein.',
    noOther: 'Is profile ke liye koi anya yojana nahi mili.'
  }
}

function SchemeExplorer({ language = 'English' }) {
  const t = TEXT[language] || TEXT.English

  const [profile, setProfile] = useState({
    age: '',
    gender: '',
    state: '',
    area: '',
    occupation: '',
    income: '',
    category: '',
    education_level: '',
    course: '',
    pmjay_beneficiary_status: 'Not sure'
  })

  const [submitted, setSubmitted] = useState(false)
  const [schemes, setSchemes] = useState([])
  const [followUpQuestions, setFollowUpQuestions] = useState([])
  const [followUpAnswers, setFollowUpAnswers] = useState({})
  const [otherSchemesOpen, setOtherSchemesOpen] = useState(false)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const primaryScheme = schemes[0] || null
  const otherSchemes = schemes.slice(1)

  const primaryFollowups = useMemo(() => {
    if (!primaryScheme) return []

    return followUpQuestions.filter(question => {
      if (!question.scheme_name) return true
      return question.scheme_name === primaryScheme.scheme_name
    })
  }, [followUpQuestions, primaryScheme])

  const pendingFollowups = useMemo(
    () => primaryFollowups.filter(item => !followUpAnswers[item.id]),
    [primaryFollowups, followUpAnswers]
  )

  function handleChange(event) {
    const { name, value } = event.target

    setProfile(previous => ({
      ...previous,
      [name]: value
    }))

    setSubmitted(false)
    setFollowUpAnswers({})
    setOtherSchemesOpen(false)
    setError('')
  }

  async function runSearch(event) {
    event?.preventDefault()

    if (loading) return

    setLoading(true)
setError('')

try {

    

      const response = await fetch(`${API_URL}/haqpath/find-schemes`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          ...profile,
          ...followUpAnswers,
          age: Number(profile.age),
          income: Number(profile.income),
          language
        })
      })

      const raw = await response.text()

      let data = {}

      try {
        data = raw ? JSON.parse(raw) : {}
      } catch {
        throw new Error(
          `Server returned an invalid response (${response.status}).`
        )
      }
    

      if (!response.ok) {
        throw new Error(data.detail || t.error)
      }

      const receivedSchemes = Array.isArray(data.results)
        ? data.results
        : []

      // Backend relevance_score order is preserved.
      setSchemes(receivedSchemes)
      setFollowUpQuestions(
        Array.isArray(data.follow_up_questions)
          ? data.follow_up_questions
          : []
      )

      setFollowUpAnswers({})
      setOtherSchemesOpen(false)
      setSubmitted(true)
    } catch (err) {
      setError(err.message || t.error)
    } finally {
      setLoading(false)
    }
  }

  function statusText(status) {
    if (language === 'Hindi') {
      if (status === 'Potentially relevant') {
        return 'Aapke liye upyogi ho sakti hai'
      }
      if (status === 'Needs more information') {
        return 'Kuch aur jaankari chahiye'
      }
      return 'Shartein match nahi hui'
    }

    if (status === 'Potentially relevant') {
      return 'May be suitable for you'
    }
    if (status === 'Needs more information') {
      return 'More information needed'
    }
    return 'Conditions do not match'
  }

  function reasonText(reason) {
    if (reason === 'All configured eligibility checks passed.') {
      return language === 'Hindi'
        ? 'Aapke diye gaye jawabon ke hisaab se configured shartein match ho rahi hain.'
        : 'The configured screening conditions match your answers so far.'
    }

    const field = reason.startsWith('Please confirm: ')
      ? reason.slice('Please confirm: '.length)
      : ''

    if (!field) return reason

    const labels = {
      has_cultivable_land: [
        'Kya aapke parivaar ke paas kheti yogya zameen hai?',
        'Does your family own cultivable agricultural land?'
      ],
      institutional_landholder: [
        'Kya zameen kisi sanstha ke naam par hai?',
        'Is the land held by an institution?'
      ],
      family_has_exclusion_category: [
        'Kya parivaar ka koi sadasya PM-KISAN ki apvaad shreni mein aata hai?',
        'Does any family member fall under a PM-KISAN exclusion category?'
      ],
      owns_pucca_house: [
        'Kya parivaar ke paas kahin pakka ghar hai?',
        'Does your family own a pucca house anywhere in India?'
      ],
      previous_housing_benefit: [
        'Kya pichhle 20 saalon mein awas yojana ka labh mila hai?',
        'Has your family received a housing benefit in the last 20 years?'
      ],
      above_80th_percentile: [
        'Kya Class 12 mein 80th percentile se upar the?',
        'Were you above the 80th percentile in Class 12?'
      ],
      regular_degree_course: [
        'Kya aap regular degree course kar rahe hain?',
        'Are you pursuing a regular degree course?'
      ],
      receiving_other_scholarship: [
        'Kya aapko koi doosri scholarship mil rahi hai?',
        'Are you receiving another scholarship?'
      ],
      dropped_after_class12: [
        'Kya aapne Class 12 ke baad padhai chhodi thi?',
        'Did you discontinue studies after Class 12?'
      ],
      pmjay_beneficiary_status: [
        'Kya aap PM-JAY labharthi suchi mein hain?',
        'Are you listed as a PM-JAY beneficiary?'
      ],
      voter_status: [
        'Kya aapka naam UP voter list mein hai ya Form-6 se apply kiya hai?',
        'Are you on the UP voter list or have you applied using Form-6?'
      ],
      aadhaar_linked_dbt_account: [
        'Kya aapka apne naam ka bank account Aadhaar aur DBT se linked hai?',
        'Do you have an Aadhaar-linked DBT account in your own name?'
      ],
      applicant_or_spouse_income_tax_payer: [
        'Kya aap ya aapke pati/patni income-tax bharte hain?',
        'Are you or your spouse an income-tax payer?'
      ],
      family_has_government_employee: [
        'Kya parivaar mein koi listed sarkari/PSU/local-body service mein hai?',
        'Does anyone in your family work in the listed government/PSU/local-body services?'
      ],
      applicant_is_government_contract_worker: [
        'Kya aap sarkari vibhag mein contract/outsourced/honorarium par kaam karti hain?',
        'Do you work in a government department on contract/outsourced/honorarium basis?'
      ],
      elected_public_representative: [
        'Kya aap ya aapke pati/patni elected public representative hain?',
        'Are you or your spouse an elected public representative?'
      ],
      another_woman_applied_in_family: [
        'Kya parivaar ki kisi doosri mahila ne apply kiya hai?',
        'Has another woman in your family already applied?'
      ]
    }

    return labels[field]?.[language === 'Hindi' ? 0 : 1] ||
      (language === 'Hindi'
        ? 'Kripya is jaankari ki pushti karein.'
        : 'Please confirm this information.')
  }

  function renderSchemeDetails(scheme, index, isPrimary = false) {
    return (
      <article
        className={`scheme-result ${isPrimary ? 'scheme-result-top' : ''}`}
        key={scheme.scheme_id || `${scheme.scheme_name}-${index}`}
      >
        {isPrimary && (
          <span className="scheme-top-label">{t.top}</span>
        )}

        <span className="eyebrow">
          {scheme.category || 'Government scheme'}
        </span>

        <h3>{scheme.scheme_name}</h3>

        <p className="scheme-status">
          <strong>{t.status}:</strong> {statusText(scheme.status)}
        </p>

        {scheme.benefits && (
          <>
            <h4>{t.benefits}</h4>
            <p>{scheme.benefits}</p>
          </>
        )}

        {scheme.income_category && (
          <p>
            <strong>
              {language === 'Hindi' ? 'Aay varg:' : 'Income category:'}
            </strong>{' '}
            {scheme.income_category}
          </p>
        )}

        {scheme.reasons?.length > 0 && (
          <>
            <h4>{t.reasons}</h4>
            <ul>
              {scheme.reasons.map((reason, i) => (
                <li key={`${scheme.scheme_id}-reason-${i}`}>
                  {reasonText(reason)}
                </li>
              ))}
            </ul>
          </>
        )}

        {scheme.documents?.length > 0 && (
          <>
            <h4>{t.docs}</h4>
            <ul>
              {scheme.documents.map((doc, i) => (
                <li key={`${scheme.scheme_id}-doc-${i}`}>
                  {doc}
                </li>
              ))}
            </ul>
          </>
        )}

        {scheme.verification_note && (
          <p className="scheme-verification-note">
            {scheme.verification_note}
          </p>
        )}

        {scheme.official_url && (
          <p>
            <a
              href={scheme.official_url}
              target="_blank"
              rel="noopener noreferrer"
            >
              {t.official}
            </a>
          </p>
        )}

        {scheme.application_url && (
          <a
            href={scheme.application_url}
            target="_blank"
            rel="noopener noreferrer"
          >
            {t.apply}
          </a>
        )}

        {isPrimary && primaryFollowups.length > 0 && (
          <div className="scheme-followups">
            <h3>{t.followups}</h3>

            {primaryFollowups.map(question => (
              <div
                className="scheme-followup-item"
                key={question.id}
              >
                <label htmlFor={`followup-${question.id}`}>
                  {question.question}
                </label>

                <select
                  id={`followup-${question.id}`}
                  value={followUpAnswers[question.id] || ''}
                  onChange={event =>
                    setFollowUpAnswers(previous => ({
                      ...previous,
                      [question.id]: event.target.value
                    }))
                  }
                >
                  <option value="">{t.selectAnswer}</option>

                  {(question.options || []).map(option => (
                    <option value={option} key={option}>
                      {option}
                    </option>
                  ))}
                </select>
              </div>
            ))}

            <button
              type="button"
              className="primary-button"
              disabled={loading || pendingFollowups.length > 0}
              onClick={() => runSearch()}
            >
              {loading ? t.updating : t.update}
            </button>

            {pendingFollowups.length > 0 && (
              <p className="scheme-followup-hint">
                {t.answerHint}
              </p>
            )}
          </div>
        )}
      </article>
    )
  }

  return (
    <section className="documents-section" id="scheme-explorer">
      <div className="documents-heading">
        <span className="eyebrow">{t.eyebrow}</span>
        <h2>{t.title}</h2>
        <p>{t.intro}</p>
      </div>

      <div className="document-panel scheme-panel">
        <form onSubmit={runSearch}>
          <h3>{t.about}</h3>

          <div className="form-section-heading">
            <span>01</span>
            <h4>{t.personal}</h4>
          </div>

          <label htmlFor="scheme-age">{t.age}</label>
          <input
            id="scheme-age"
            type="number"
            name="age"
            min="1"
            max="120"
            required
            value={profile.age}
            onChange={handleChange}
            placeholder={language === 'Hindi' ? 'Umar darj karein' : 'Enter your age'}
          />

          <label htmlFor="scheme-gender">{t.gender}</label>
          <select
            id="scheme-gender"
            name="gender"
            required
            value={profile.gender}
            onChange={handleChange}
          >
            <option value="">{t.genderSelect}</option>
            <option value="Female">{t.female}</option>
            <option value="Male">{t.male}</option>
            <option value="Other">{t.other}</option>
          </select>

          <label htmlFor="scheme-state">{t.state}</label>
          <input
            id="scheme-state"
            type="text"
            name="state"
            required
            value={profile.state}
            onChange={handleChange}
            placeholder={t.statePlaceholder}
          />

          <div className="form-section-heading">
            <span>02</span>
            <h4>
              {language === 'Hindi' ? 'Rehne ki jaankari' : 'Residence & work'}
            </h4>
          </div>

          <label htmlFor="scheme-area">{t.area}</label>
          <select
            id="scheme-area"
            name="area"
            required
            value={profile.area}
            onChange={handleChange}
          >
            <option value="">{t.selectArea}</option>
            <option value="Urban">{t.urban}</option>
            <option value="Rural">{t.rural}</option>
          </select>

          <label htmlFor="scheme-occupation">{t.occupation}</label>
          <select
            id="scheme-occupation"
            name="occupation"
            required
            value={profile.occupation}
            onChange={handleChange}
          >
            <option value="">{t.selectOccupation}</option>
            <option value="Student">{t.student}</option>
            <option value="Farmer">{t.farmer}</option>
            <option value="Employed">{t.employed}</option>
            <option value="Self-employed">{t.selfEmployed}</option>
            <option value="Unemployed">{t.unemployed}</option>
            <option value="Homemaker">{t.homemaker}</option>
            <option value="Senior citizen">{t.senior}</option>
            <option value="Other">{t.otherOccupation}</option>
          </select>

          {profile.occupation === 'Student' && (
            <>
              <div className="form-section-heading">
                <span>03</span>
                <h4>
                  {language === 'Hindi' ? 'Shiksha ki jaankari' : 'Education details'}
                </h4>
              </div>

              <label htmlFor="scheme-education">{t.education}</label>
              <select
                id="scheme-education"
                name="education_level"
                value={profile.education_level}
                onChange={handleChange}
              >
                <option value="">{t.selectEducation}</option>
                <option value="School">{t.school}</option>
                <option value="Undergraduate">{t.undergraduate}</option>
                <option value="Postgraduate">{t.postgraduate}</option>
                <option value="Diploma">{t.diploma}</option>
                <option value="Other">{t.otherEducation}</option>
              </select>

              <label htmlFor="scheme-course">{t.course}</label>
              <input
                id="scheme-course"
                name="course"
                value={profile.course}
                onChange={handleChange}
                placeholder={t.coursePlaceholder}
              />
            </>
          )}

          <div className="form-section-heading">
            <span>04</span>
            <h4>
              {language === 'Hindi' ? 'Aay aur anya jaankari' : 'Income & other details'}
            </h4>
          </div>

          <label htmlFor="scheme-income">{t.income}</label>
          <input
            id="scheme-income"
            type="number"
            name="income"
            min="0"
            step="1"
            required
            value={profile.income}
            onChange={handleChange}
            placeholder={language === 'Hindi' ? 'Saalana aay darj karein' : 'Enter annual family income'}
          />

          <label htmlFor="scheme-category">{t.category}</label>
          <select
            id="scheme-category"
            name="category"
            value={profile.category}
            onChange={handleChange}
          >
            <option value="">{t.prefer}</option>
            <option value="General">General</option>
            <option value="OBC">OBC</option>
            <option value="SC">SC</option>
            <option value="ST">ST</option>
            <option value="EWS">EWS</option>
          </select>

          <label htmlFor="scheme-pmjay">{t.pmjay}</label>
          <select
            id="scheme-pmjay"
            name="pmjay_beneficiary_status"
            value={profile.pmjay_beneficiary_status}
            onChange={handleChange}
          >
            <option value="Not sure">{t.notSure}</option>
            <option value="Yes">{t.yes}</option>
            <option value="No">{t.no}</option>
          </select>

          <button
            className="primary-button"
            type="submit"
            disabled={loading}
          >
            {loading ? t.loading : t.find}
          </button>

          {error && (
            <p className="empty-message" role="alert">
              {error}
            </p>
          )}
        </form>

        {submitted && (
          <div className="scheme-results" aria-live="polite">
            <h2>{t.results}</h2>

            {schemes.length === 0 ? (
              <div className="scheme-result">
                <p>{t.noResults}</p>
              </div>
            ) : (
              <>
                {renderSchemeDetails(primaryScheme, 0, true)}

                {otherSchemes.length > 0 && (
                  <div className="scheme-other-section">
                    <button
                      type="button"
                      className="scheme-other-toggle"
                      aria-expanded={otherSchemesOpen}
                      onClick={() => setOtherSchemesOpen(value => !value)}
                    >
                      <span>
                        <strong>{t.otherSchemes}</strong>
                        <small>
                          {otherSchemes.length} {language === 'Hindi' ? 'anya yojanaein' : 'additional schemes'}
                        </small>
                      </span>

                      <span aria-hidden="true">
                        {otherSchemesOpen ? '−' : '+'}
                      </span>
                    </button>

                    {otherSchemesOpen && (
                      <div className="scheme-other-list">
                        {otherSchemes.map((scheme, index) =>
                          renderSchemeDetails(scheme, index + 1, false)
                        )}
                      </div>
                    )}
                  </div>
                )}
              </>
            )}

            <p className="eligibility-disclaimer">
              {t.disclaimer}
            </p>
          </div>
        )}
      </div>
    </section>
  )
}

export default SchemeExplorer
