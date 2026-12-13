# Find My 🎒

**A University Lost and Found Management System**

## About

Find My is a university-based Lost and Found Management System designed to help students report, find, and recover lost belongings through a centralized platform.

Students can create lost and found listings, browse and search active items, view listing details, and contact reporters. Staff members can review and manage listings, update their statuses, and remove inappropriate entries.

## Features

**Students**
- Log in using a university account.
- Create LOST and FOUND listings.
- Browse and search active listings.
- View listing details and contact the reporter.
- Mark their own listings as returned.

**Staff**
- View and search all non-deleted listings.
- Mark active listings as returned.
- Soft-delete inappropriate or invalid listings.

## Project Scope

The project focuses on listing management, searching, viewing item details, authentication, and staff moderation.

In-app messaging, automated item matching, notifications, and online ownership verification are not included in the current scope. Physical handover and ownership verification take place outside the system.

## Backend (Flask + SQLite)

A REST backend implementing the SRS and design documents is available in [`backend/`](backend/).
See [`backend/README.md`](backend/README.md) for setup and [`backend/API.md`](backend/API.md) for endpoint contracts.

## Documentation

Project requirements and design documents are available in the [`docs/`](docs/) directory.

| Document | Description |
|---|---|
| [SRS](docs/SRS.md) | Software Requirements Specification |
| [User Stories](docs/userStory.md) | User requirements and system interactions |
| [Activity Diagram](docs/ActivityDiagram.md) | Main system workflows |
| [Class Diagram](docs/design/class-diagram.svg) | UML class diagram |
| [PlantUML Source](docs/design/class-diagram.puml) | Editable source of the class diagram |
| [Manage Listings](docs/features/manage_listings.feature) | Gherkin feature scenarios |
| [View Item Details](docs/features/view_item_details.feature) | Gherkin feature scenarios |

## Project Status

**Analysis and Design Phase**

The project is currently in the requirements analysis and system design phase. Technology selection and implementation have not yet started.

## Team Members

- [isetareh](https://github.com/isetareh)
- [yasinNik](https://github.com/yasinNik)
- [Alihn2005](https://github.com/Alihn2005)
- [Benyamin-mirzajavadi](https://github.com/Benyamin-mirzajavadi)
- [RealMorteza](https://github.com/RealMorteza)

---

*Find My — Making lost and found easier within the university community.*
