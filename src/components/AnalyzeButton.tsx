import "./AnalyzeButton.css"
type AnalyzeButtonProps = {
  resume: File | null
  jobDescription: string
  setResume: React.Dispatch<React.SetStateAction<File | null>>
  setJobDescription: React.Dispatch<React.SetStateAction<string>>
  setAnalysisResult: React.Dispatch<React.SetStateAction<any>>
}

function AnalyzeButton({
  resume,
  jobDescription,
  setResume,
  setJobDescription,
  setAnalysisResult,
}: AnalyzeButtonProps) {

  async function handleAnalyze() {

    if (!resume) {
      alert("Please upload your resume")
      return
    }

    if (!jobDescription.trim()) {
      alert("Please enter a job description")
      return
    }

    const formData = new FormData()

    formData.append("resume", resume)
    formData.append("job_description", jobDescription)

    try {
      const response = await fetch(
        "http://127.0.0.1:8000/analyze",
        {
          method: "POST",
          body: formData,
        }
      )

      const data = await response.json()

      console.log("Analysis Result:", data)

      setAnalysisResult(data)

    } catch (error) {
      console.error("Analysis failed:", error)

      alert("Failed to connect to the backend")
    }
  }

  return (
  <div className="analyze-button-container">
    <button
      className="analyze-button"
      onClick={handleAnalyze}
    >
      Analyze Resume
      <span>→</span>
    </button>
  </div>
)
}

export default AnalyzeButton