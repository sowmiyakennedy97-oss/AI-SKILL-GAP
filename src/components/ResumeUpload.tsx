import { useRef, useEffect } from "react"
import "./ResumeUpload.css"

type ResumeUploadProps = {
  resume: File | null
  setResume: React.Dispatch<React.SetStateAction<File | null>>
}

function ResumeUpload({
  resume,
  setResume,
}: ResumeUploadProps) {
  const fileInputRef = useRef<HTMLInputElement>(null)

  useEffect(() => {
    if (resume === null && fileInputRef.current) {
      fileInputRef.current.value = ""
    }
  }, [resume])

  function handleFileChange(
    event: React.ChangeEvent<HTMLInputElement>
  ) {
    const file = event.target.files?.[0] || null
    setResume(file)
  }

  return (
    <div className="resume-upload-card">

      <div className="upload-icon">
        ↑
      </div>

      <h2>Upload Your Resume</h2>

      <p className="upload-description">
        Upload your resume to analyze its compatibility
        with your target job.
      </p>

      <p className="upload-formats">
        Supported formats: PDF, DOC, DOCX
      </p>

      <input
        ref={fileInputRef}
        type="file"
        accept=".pdf,.doc,.docx"
        onChange={handleFileChange}
        hidden
      />

      <button
        type="button"
        className="choose-file-button"
        onClick={() => fileInputRef.current?.click()}
      >
        Choose Resume
      </button>

      {resume && (
        <div className="selected-file">

          <div className="file-check">
            ✓
          </div>

          <div className="selected-file-info">
            <strong>{resume.name}</strong>

            <span>
              {(resume.size / 1024).toFixed(1)} KB • Ready to analyze
            </span>
          </div>

        </div>
      )}

    </div>
  )
}

export default ResumeUpload