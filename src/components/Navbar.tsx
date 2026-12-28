
import "./Navbar.css"

type NavbarProps = {
  title: string
}

function Navbar({ title }: NavbarProps) {
  return (
    <header className="navbar">
      <div className="navbar-container">

        <div className="logo">
          <img
            src="/ai-skill-gap-logo.png"
            alt={title}
          />
        </div>

        <nav className="nav-links">
          <a href="#">Home</a>
          <a href="#">Analyze</a>
          <a href="#">About</a>
        </nav>

      </div>
    </header>
  )
}

export default Navbar
