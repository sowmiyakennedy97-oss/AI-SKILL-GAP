import { useState } from "react"

import Navbar from "./components/Navbar"
import ResumeUpload from "./components/ResumeUpload"
import JobDescription from "./components/JobDescription"
import AnalyzeButton from "./components/AnalyzeButton"
import Results from "./components/Results"

function App() {
  const [resume, setResume] = useState<File | null>(null)
  const [jobDescription, setJobDescription] = useState("")
  const [analysisResult, setAnalysisResult] = useState<any>(null)

  return (
    <div>

      {/* Navigation */}
      <Navbar title="AI Skill Gap" />

      {/* Hero Section */}
      <h1 className="hero-title">
        AI Resume & Job Match Analyzer
      </h1>

      <p className="hero-description">
        Analyze your resume against a target job and discover where you can improve.
      </p>

      {/* Resume + Job Description */}
      <div className="analysis-inputs">

        <ResumeUpload
          resume={resume}
          setResume={setResume}
        />

        <JobDescription
          jobDescription={jobDescription}
          setJobDescription={setJobDescription}
        />

      </div>

      {/* Analyze Button */}
      <AnalyzeButton
        resume={resume}
        jobDescription={jobDescription}
        setResume={setResume}
        setJobDescription={setJobDescription}
        setAnalysisResult={setAnalysisResult}
      />

      

      {/* Results */}
      {analysisResult && (
        <Results
          result={analysisResult}
        />
      )}

    </div>
  )
}

export default App