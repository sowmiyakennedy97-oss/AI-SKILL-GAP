
import "./Results.css"

type ResultsProps = {
  result: any
}

type RecommendationSections = {
  priority: string
  skills: string
  resume: string
  keywords: string
  alignment: string
}

// Remove Markdown formatting and unnecessary symbols
function cleanText(text: string) {
  return text
    .replace(/\\([*#_])/g, "$1")
    .replace(/\*\*/g, "")
    .replace(/(?<!\w)\*(?!\w)/g, "")
    .replace(/`/g, "")
    .replace(/^\s*#{1,6}\s*/gm, "")
    .replace(/\r/g, "")
    .trim()
}

// Divide Gemini recommendations into sections
function parseAIRecommendations(text: string): RecommendationSections {
  const sections: RecommendationSections = {
    priority: "",
    skills: "",
    resume: "",
    keywords: "",
    alignment: "",
  }

  const parts = text.split(/###\s+/)

  parts.forEach((part) => {
    const lines = part.trim().split("\n")
    const heading = lines[0]?.toLowerCase() || ""
    const content = lines.slice(1).join("\n").trim()

    if (heading.includes("priority improvements")) {
      sections.priority = content
    } else if (heading.includes("skills to develop")) {
      sections.skills = content
    } else if (heading.includes("resume improvements")) {
      sections.resume = content
    } else if (heading.includes("keyword improvements")) {
      sections.keywords = content
    } else if (heading.includes("job alignment")) {
      sections.alignment = content
    }
  })

  return sections
}

// Convert recommendations into clean, readable points
function formatRecommendations(content: string) {
  if (!content) {
    return ["No recommendations available."]
  }

  const cleaned = cleanText(content)

  const points = cleaned
    .split(/\n|(?=\s*\d+\.\s+)/)
    .map((item) =>
      item.replace(/^\s*\d+\.\s*/, "")
        .replace(/^\s*[-•]\s*/, "")
        .trim()
    )
    .filter(Boolean)

  return points.length ? points : ["No recommendations available."]
}

// Score circle
function ScoreCard({
  title,
  score,
}: {
  title: string
  score: number
}) {
  const value = Math.max(0, Math.min(100, Number(score) || 0))

  return (
    <div className="score-card">
      <div
        className="score-circle"
        style={{
          background: `conic-gradient(
            #8054C7 ${value}%,
            #EDE7F7 ${value}% 100%
          )`,
        }}
      >
        <div className="score-circle-inner">
          <span>{value}%</span>
        </div>
      </div>

      <h3>{title}</h3>
    </div>
  )
}

// Reusable AI recommendation card
function RecommendationCard({
  title,
  icon,
  content,
  wide = false,
}: {
  title: string
  icon: string
  content: string
  wide?: boolean
}) {
  const points = formatRecommendations(content)

  return (
    <div className={`ai-card ${wide ? "ai-card-wide" : ""}`}>
      <div className="ai-card-header">
        <span className="ai-icon">{icon}</span>
        <h3>{title}</h3>
      </div>

      <ul className="ai-content">
        {points.map((point, index) => (
          <li key={index}>{point}</li>
        ))}
      </ul>
    </div>
  )
}

function Results({ result }: ResultsProps) {
  const aiRecommendations = parseAIRecommendations(
    result.ai_recommendations || ""
  )

  return (
    <section className="results">

      {/* Results Header */}
      <div className="results-header">
        <h2>Resume Analysis Results</h2>
        <p>
          Here's how your resume matches the target job
          and where you can improve.
        </p>
      </div>

      {/* Score Cards */}
      <div className="score-grid">
        <ScoreCard
          title="ATS Compatibility"
          score={result.ats_score}
        />

        <ScoreCard
          title="Job Match"
          score={result.match_score}
        />

        <ScoreCard
          title="Semantic Match"
          score={result.semantic_score}
        />

        <ScoreCard
          title="Resume Structure"
          score={result.structure_score}
        />
      </div>

      {/* Skills Analysis */}
      <div className="results-grid">

        <div className="result-card">
          <h3>Required Skills</h3>

          <h4>Matched Skills</h4>
          <div className="skill-list">
            {(result.matched_required || []).map(
              (skill: string) => (
                <span
                  className="skill matched"
                  key={skill}
                >
                  ✓ {skill}
                </span>
              )
            )}
          </div>

          <h4>Missing Skills</h4>
          <div className="skill-list">
            {(result.missing_required || []).map(
              (skill: string) => (
                <span
                  className="skill missing"
                  key={skill}
                >
                  ✕ {skill}
                </span>
              )
            )}
          </div>
        </div>

        <div className="result-card">
          <h3>Preferred Skills</h3>

          <h4>Matched Skills</h4>
          <div className="skill-list">
            {(result.matched_preferred || []).map(
              (skill: string) => (
                <span
                  className="skill matched"
                  key={skill}
                >
                  ✓ {skill}
                </span>
              )
            )}
          </div>

          <h4>Missing Skills</h4>
          <div className="skill-list">
            {(result.missing_preferred || []).map(
              (skill: string) => (
                <span
                  className="skill missing"
                  key={skill}
                >
                  ✕ {skill}
                </span>
              )
            )}
          </div>
        </div>

      </div>

      {/* Keyword Analysis */}
      <div className="result-card keyword-card">
        <h3>Keyword Analysis</h3>

        <h4>Matched Keywords</h4>
        <div className="skill-list">
          {(result.matched_keywords || []).map(
            (keyword: string) => (
              <span
                className="skill matched"
                key={keyword}
              >
                ✓ {keyword}
              </span>
            )
          )}
        </div>

        <h4>Missing Keywords</h4>
        <div className="skill-list">
          {(result.missing_keywords || []).map(
            (keyword: string) => (
              <span
                className="skill missing"
                key={keyword}
              >
                ✕ {keyword}
              </span>
            )
          )}
        </div>
      </div>

      {/* AI Recommendations */}
      <div className="ai-section">

        <div className="results-header">
          <h2>AI Recommendations</h2>
          <p>
            Practical suggestions to improve your resume
            and strengthen your job match.
          </p>
        </div>

        <div className="ai-recommendation-grid">

          <RecommendationCard
            title="Priority Improvements"
            icon="✦"
            content={aiRecommendations.priority}
          />

          <RecommendationCard
            title="Skills to Develop"
            icon="◈"
            content={aiRecommendations.skills}
          />

          <RecommendationCard
            title="Resume Improvements"
            icon="✎"
            content={aiRecommendations.resume}
          />

          <RecommendationCard
            title="Keyword Improvements"
            icon="⌕"
            content={aiRecommendations.keywords}
          />

          <RecommendationCard
            title="Job Alignment"
            icon="◎"
            content={aiRecommendations.alignment}
            wide
          />

        </div>
      </div>

    </section>
  )
}

export default Results
