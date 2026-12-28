import { useState } from "react"
function SkillInput() {
    const [skills, setSkills] = useState("")
  return (
    <div>
      <h2>Your Skills</h2>
      <input type="text" placeholder="Enter your skills" />
    </div>
  )
}

export default SkillInput