
import { useState } from "react"

function SkillInput() {
  const [skills, setSkills] = useState("")

  return (
    <div>
      <h2>Your Skills</h2>
      <input
        type="text"
        placeholder="Enter your skills"
        value={skills}
        onChange={(e) => setSkills(e.target.value)}
      />
    </div>
  )
}

export default SkillInput
