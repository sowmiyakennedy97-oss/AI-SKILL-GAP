
import StatsCard from "./statscard"

type DashboardProps = {
  analysisResult: any
}

function Dashboard({ analysisResult }: DashboardProps) {
  const matchedSkills =
    analysisResult.matched_required.length +
    analysisResult.matched_preferred.length

  const missingSkills =
    analysisResult.missing_required.length +
    analysisResult.missing_preferred.length

  const matchScore = analysisResult.match_score
  const atsScore = analysisResult.ats_score

  return (
    <section className="dashboard">
      <div className="dashboard-header">
        <h2>Analysis Overview</h2>
        <p>
          Track your resume performance against the target job.
        </p>
      </div>

      <div className="stats-grid">
        <StatsCard
          title="Skills Matched"
          value={matchedSkills}
        />

        <StatsCard
          title="Skills Missing"
          value={missingSkills}
        />

        <StatsCard
          title="Job Match"
          value={matchScore}
        />

        <StatsCard
          title="ATS Compatibility"
          value={atsScore}
        />
      </div>
    </section>
  )
}

export default Dashboard

    </section>
  )
}

export default Dashboard
