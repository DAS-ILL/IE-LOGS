# Changelog

All notable changes to this project will be documented in this file.

## [Latest] - 2025-11-13

### Added
- New `/api/team-filter-options` endpoint for Team Projects dashboard
- Separate filter option loading for Team Projects vs My Projects
- All team members now visible in Team Projects "Created By" dropdown
- Quick search filters for Team Projects, My Projects, and Admin dashboards

### Fixed
- Team Projects exact matching for "Created By" field (prevents "Test User" matching "Test User1")
- Dropdown values now show only relevant options per user role:
  - Admin sees all values from all projects
  - Users see only values from their own projects (My Projects)
- Filter endpoint now respects user context and role

### Changed
- Refactored filter options into two separate API endpoints
- Improved frontend filter dropdown population logic
- Enhanced filter matching to use exact equality for "Created By"

### Technical Details
- Backend: Added `/api/team-filter-options` endpoint (line 1591 in app.py)
- Frontend: Split filter option loading into `populateTeamProjectsFilterDropdowns()` and `populateMyProjectsFilterDropdowns()`
- Improved `filterTeamProjectsInPlace()` with exact matching for creator names

## [Previous Versions]

### [v1.3] - 2025-11-13
- Bulk delete functionality implemented
- Checkbox multi-select for projects
- Admin dashboard enhancements

### [v1.2] - 2025-11-12
- Advanced filtering modal with checkboxes
- Time tracking features
- Project status and stage management

### [v1.1] - 2025-11-11
- Basic dashboard layout
- CRUD operations for projects
- User authentication

### [v1.0] - Initial Release
- Project creation and tracking
- Basic filtering
