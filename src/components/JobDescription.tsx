import "./JobDescription.css"

type JobDescriptionProps = {
  jobDescription: string
  setJobDescription: React.Dispatch<React.SetStateAction<string>>
}

function JobDescription({
  jobDescription,
  setJobDescription,
}: JobDescriptionProps) {
  return (
    <div className="job-description-card">

      <div className="jd-icon">
        ✦
      </div>

      <h2>Job Description</h2>

      <p className="jd-description">
        Paste the job description to compare your resume
        against the role requirements.
      </p>

      <textarea
        className="jd-textarea"
        placeholder="Paste the job description here..."
        value={jobDescription}
        onChange={(e) => setJobDescription(e.target.value)}
      />

      <div className="jd-footer">
        <span>
          {jobDescription.length} characters
        </span>

        <span>
          Job requirements
        </span>
      </div>

    </div>
  )
}

export default JobDescription