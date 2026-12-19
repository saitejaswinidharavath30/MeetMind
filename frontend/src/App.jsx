import { useState, useEffect } from "react";
import "./App.css";
import API from "./api";

import {
  LayoutDashboard,
  Users,
  NotebookPen,
  CalendarDays,
  BrainCircuit,
  Bell,
  Plus,
  Clock,
  ArrowLeft,
  Search
} from "lucide-react";

function App() {
  const [page, setPage] = useState("dashboard");

  // Contacts
  const [contacts, setContacts] = useState([]);
  const [searchTerm, setSearchTerm] = useState("");

  const [form, setForm] = useState({
    name: "",
    email: "",
    phone: "",
    company: "",
    designation: ""
  });

  // Meeting Notes
  const [meetingNotes, setMeetingNotes] = useState([]);

  const [noteForm, setNoteForm] = useState({
    contact: "",
    title: "",
    date: "",
    discussion: "",
    decisions: "",
    promises: "",
    pending: ""
  });

  // Meeting Preparation
  const [selectedContact, setSelectedContact] = useState("");
  const [generatedBrief, setGeneratedBrief] = useState(null);

  // Load contacts from Flask backend
  useEffect(() => {
    fetchContacts();
  }, []);

  async function fetchContacts() {
    try {
      const response = await API.get("/contacts");
      setContacts(response.data);
    } catch (error) {
      console.error("Error loading contacts:", error);
      alert("Unable to load contacts from backend");
    }
  }

  // Contact functions
  function handleChange(e) {
    setForm({
      ...form,
      [e.target.name]: e.target.value
    });
  }

  // Add contact to database
  async function handleSubmit(e) {
    e.preventDefault();

    try {
      await API.post("/contacts", {
        name: form.name,
        email: form.email,
        phone: form.phone,
        organization: form.company
      });

      await fetchContacts();

      setForm({
        name: "",
        email: "",
        phone: "",
        company: "",
        designation: ""
      });

      alert("Contact saved successfully!");

    } catch (error) {
      console.error("Error saving contact:", error);
      alert("Unable to save contact. Please try again.");
    }
  }

  // Delete contact from database
  async function deleteContact(contactId) {
    try {
      await API.delete(`/contacts/${contactId}`);

      await fetchContacts();

      alert("Contact deleted successfully!");

    } catch (error) {
      console.error("Error deleting contact:", error);

      alert(
        error.response?.data?.error ||
        "Unable to delete contact."
      );
    }
  }

  // Meeting Notes functions
  function handleNoteChange(e) {
    setNoteForm({
      ...noteForm,
      [e.target.name]: e.target.value
    });
  }

  function handleNoteSubmit(e) {
    e.preventDefault();

    setMeetingNotes([...meetingNotes, noteForm]);

    setNoteForm({
      contact: "",
      title: "",
      date: "",
      discussion: "",
      decisions: "",
      promises: "",
      pending: ""
    });

    alert("Meeting notes saved successfully!");
  }

  // Generate Meeting Brief
  function handleGenerateBrief() {
    if (!selectedContact) {
      alert("Please select a contact first!");
      return;
    }

    const notes = meetingNotes.filter(
      note => note.contact === selectedContact
    );

    setGeneratedBrief({
      contact: selectedContact,
      notes: notes
    });
  }

  return (
    <div className="app">

      {/* Sidebar */}
      <aside className="sidebar">

        <h2 className="logo">
          <BrainCircuit /> MeetMind
        </h2>

        <p className="menu-title">MAIN MENU</p>

        <nav>

          <a
            href="#"
            className={page === "dashboard" ? "active" : ""}
            onClick={(e) => {
              e.preventDefault();
              setPage("dashboard");
            }}
          >
            <LayoutDashboard /> Dashboard
          </a>

          <a
            href="#"
            className={page === "contacts" ? "active" : ""}
            onClick={(e) => {
              e.preventDefault();
              setPage("contacts");
            }}
          >
            <Users /> Contacts
          </a>

          <a
            href="#"
            className={page === "notes" ? "active" : ""}
            onClick={(e) => {
              e.preventDefault();
              setPage("notes");
            }}
          >
            <NotebookPen /> Meeting Notes
          </a>

          <a
            href="#"
            className={page === "preparation" ? "active" : ""}
            onClick={(e) => {
              e.preventDefault();
              setPage("preparation");
            }}
          >
            <CalendarDays /> Meeting Preparation
          </a>

        </nav>

        <div className="sidebar-footer">
          <BrainCircuit />
          <p>AI Meeting Assistant</p>
          <small>Your meetings, remembered.</small>
        </div>

      </aside>

      {/* Main Content */}
      <main className="main">

        {/* Topbar */}
        <header className="topbar">

          <div>
            <h2>
              {page === "dashboard" && "Dashboard"}
              {page === "contacts" && "Contacts"}
              {page === "notes" && "Meeting Notes"}
              {page === "preparation" && "Meeting Preparation"}
            </h2>

            <p>Welcome to MeetMind</p>
          </div>

          <div className="user">
            <Bell />
            <span>My Workspace</span>
          </div>

        </header>

        {/* Dashboard */}
        {page === "dashboard" && (
          <>
            <section className="welcome">
              <div>
                <h1>Welcome to MeetMind 👋</h1>
                <p>Prepare smarter. Remember everything.</p>
              </div>
              <BrainCircuit size={75} />
            </section>

            <section className="stats">

              <div className="stat-card">
                <Users />
                <p>Total Contacts</p>
                <h2>{contacts.length}</h2>
              </div>

              <div className="stat-card">
                <CalendarDays />
                <p>Total Meetings</p>
                <h2>{meetingNotes.length}</h2>
              </div>

              <div className="stat-card">
                <Clock />
                <p>Upcoming Meetings</p>
                <h2>05</h2>
              </div>

              <div className="stat-card">
                <BrainCircuit />
                <p>AI Briefs Generated</p>
                <h2>{generatedBrief ? 1 : 0}</h2>
              </div>

            </section>

            <section className="section">
              <h2>Quick Actions</h2>

              <div className="actions">
                <button onClick={() => setPage("contacts")}>
                  <Plus /> Add Contact
                </button>

                <button onClick={() => setPage("notes")}>
                  <NotebookPen /> Add Meeting Notes
                </button>

                <button onClick={() => setPage("preparation")}>
                  <CalendarDays /> Prepare Meeting
                </button>
              </div>
            </section>
          </>
        )}

        {/* Contacts Page */}
        {page === "contacts" && (
          <section className="contact-section">

            <button
              className="back-button"
              onClick={() => setPage("dashboard")}
            >
              <ArrowLeft size={18} /> Back to Dashboard
            </button>

            <div className="contact-heading">
              <h1>Add New Contact</h1>
              <p>Enter the person's information below.</p>
            </div>

            <form className="contact-form" onSubmit={handleSubmit}>

              <label>Full Name</label>
              <input
                name="name"
                placeholder="Enter full name"
                value={form.name}
                onChange={handleChange}
                required
              />

              <label>Email Address</label>
              <input
                type="email"
                name="email"
                placeholder="Enter email address"
                value={form.email}
                onChange={handleChange}
                required
              />

              <label>Phone Number</label>
              <input
                type="tel"
                name="phone"
                placeholder="Enter phone number"
                value={form.phone}
                onChange={handleChange}
                required
              />

              <label>Company</label>
              <input
                name="company"
                placeholder="Enter company name"
                value={form.company}
                onChange={handleChange}
                required
              />

              <label>Designation</label>
              <input
                name="designation"
                placeholder="Enter job designation"
                value={form.designation}
                onChange={handleChange}
                required
              />

              <button type="submit" className="save-button">
                <Plus size={18} /> Save Contact
              </button>

            </form>

            {/* Search Contacts */}
            <div className="saved-contacts">

              <h2>Saved Contacts ({contacts.length})</h2>

              <div className="search-box">
                <Search size={20} />

                <input
                  type="text"
                  placeholder="Search by name or company..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                />
              </div>

              {contacts.filter((contact) =>
                (contact.name || "").toLowerCase().includes(searchTerm.toLowerCase()) ||
                (contact.organization || contact.company || "")
                  .toLowerCase().includes(searchTerm.toLowerCase())
              ).map((contact) => (

                <div className="meeting-card" key={contact.id}>
                  <div>
                    <h3>{contact.name}</h3>
                    <p>
                      {contact.organization || contact.company || ""}
                      {contact.designation ? ` · ${contact.designation}` : ""}
                    </p>
                    <p>{contact.email}</p>
                    <p>{contact.phone}</p>
                  </div>

                  <button
                    className="delete-button"
                    onClick={() => deleteContact(contact.id)}
                  >
                    Delete
                  </button>
                </div>

              ))}

            </div>

          </section>
        )}

        {/* Meeting Notes Page */}
        {page === "notes" && (
          <section className="contact-section">

            <div className="contact-heading">
              <h1>Add Meeting Notes</h1>
              <p>Record your previous meeting information.</p>
            </div>

            <form className="contact-form" onSubmit={handleNoteSubmit}>

              <label>Select Contact</label>
              <select
                name="contact"
                value={noteForm.contact}
                onChange={handleNoteChange}
                required
              >
                <option value="">Choose Contact</option>

                {contacts.map((contact) => (
                  <option key={contact.id} value={contact.name}>
                    {contact.name}
                  </option>
                ))}
              </select>

              <label>Meeting Title</label>
              <input
                name="title"
                placeholder="Enter meeting title"
                value={noteForm.title}
                onChange={handleNoteChange}
                required
              />

              <label>Meeting Date</label>
              <input
                type="date"
                name="date"
                value={noteForm.date}
                onChange={handleNoteChange}
                required
              />

              <label>Discussion Points</label>
              <textarea
                name="discussion"
                placeholder="What was discussed?"
                value={noteForm.discussion}
                onChange={handleNoteChange}
                required
              />

              <label>Decisions Made</label>
              <textarea
                name="decisions"
                placeholder="What decisions were made?"
                value={noteForm.decisions}
                onChange={handleNoteChange}
              />

              <label>Promises Made</label>
              <textarea
                name="promises"
                placeholder="What did you promise?"
                value={noteForm.promises}
                onChange={handleNoteChange}
              />

              <label>Pending Tasks</label>
              <textarea
                name="pending"
                placeholder="What tasks are remaining?"
                value={noteForm.pending}
                onChange={handleNoteChange}
              />

              <button type="submit" className="save-button">
                Save Meeting Notes
              </button>

            </form>

            <div className="saved-contacts">
              <h2>Saved Meeting Notes ({meetingNotes.length})</h2>

              {meetingNotes.map((note, index) => (
                <div className="meeting-card" key={index}>
                  <div>
                    <h3>{note.title}</h3>
                    <p>{note.contact} · {note.date}</p>
                    <p>{note.discussion}</p>
                    <p>Decisions: {note.decisions}</p>
                    <p>Promises: {note.promises}</p>
                    <p>Pending: {note.pending}</p>
                  </div>
                </div>
              ))}

            </div>

          </section>
        )}

        {/* Meeting Preparation Page */}
        {page === "preparation" && (
          <section className="contact-section">

            <div className="contact-heading">
              <h1>Meeting Preparation</h1>
              <p>Prepare for your next meeting with AI assistance.</p>
            </div>

            <div className="contact-form">

              <label>Select Contact</label>

              <select
                value={selectedContact}
                onChange={(e) => {
                  setSelectedContact(e.target.value);
                  setGeneratedBrief(null);
                }}
              >
                <option value="">Choose Contact</option>

                {contacts.map((contact) => (
                  <option key={contact.id} value={contact.name}>
                    {contact.name}
                  </option>
                ))}
              </select>

              <button
                className="save-button"
                onClick={handleGenerateBrief}
              >
                <BrainCircuit size={18} />
                Generate Meeting Brief
              </button>

            </div>

            {generatedBrief && (
              <div className="saved-contacts">

                <h2>AI Meeting Brief</h2>

                <div className="meeting-card">
                  <div>
                    <h3>Contact: {generatedBrief.contact}</h3>
                    <p>Previous Meeting Summary</p>
                  </div>
                </div>

                {generatedBrief.notes.length === 0 ? (
                  <p>No previous meeting notes found.</p>
                ) : (
                  generatedBrief.notes.map((note, index) => (
                    <div className="meeting-card" key={index}>
                      <div>
                        <h3>{note.title}</h3>
                        <p>Meeting Date: {note.date}</p>

                        <h4>Discussion Points</h4>
                        <p>{note.discussion}</p>

                        <h4>Decisions Made</h4>
                        <p>{note.decisions || "None recorded"}</p>

                        <h4>Promises Made</h4>
                        <p>{note.promises || "None recorded"}</p>

                        <h4>Pending Tasks</h4>
                        <p>{note.pending || "None recorded"}</p>
                      </div>
                    </div>
                  ))
                )}

              </div>
            )}

          </section>
        )}

      </main>
    </div>
  );
}

export default App;
