-- ============================================================================
-- IE LOGS DATABASE SETUP SCRIPT
-- Database: IE_LOGS_DB
-- Description: Project tracking and time management system
-- Created for: Independent Engineering
-- ============================================================================

-- Create Database
IF NOT EXISTS (SELECT * FROM sys.databases WHERE name = 'IE_LOGS_DB')
BEGIN
    CREATE DATABASE IE_LOGS_DB
END
GO

USE IE_LOGS_DB
GO

-- ============================================================================
-- TABLE 1: Users (Domain Users)
-- ============================================================================
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'Users')
BEGIN
    CREATE TABLE Users (
        UserID INT IDENTITY(1,1) PRIMARY KEY,
        DomainUsername NVARCHAR(255) UNIQUE NOT NULL,
        FullName NVARCHAR(255) NOT NULL,
        Email NVARCHAR(255),
        IsActive BIT DEFAULT 1,
        CreatedDate DATETIME DEFAULT GETDATE(),
        LastModifiedDate DATETIME DEFAULT GETDATE()
    )
END
GO

-- ============================================================================
-- TABLE 2: Project Court Lookup
-- ============================================================================
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'ProjectCourt')
BEGIN
    CREATE TABLE ProjectCourt (
        ProjectCourtID INT IDENTITY(1,1) PRIMARY KEY,
        CourtName NVARCHAR(100) UNIQUE NOT NULL,
        Description NVARCHAR(500),
        IsActive BIT DEFAULT 1
    )
END
GO

-- Insert Project Court Values
DELETE FROM ProjectCourt
INSERT INTO ProjectCourt (CourtName, Description, IsActive) VALUES
('New', 'New Project', 1),
('Rereview-QSS', 'Re-review QSS', 1),
('Rereview-Illuminei', 'Re-review Illuminei', 1)
GO

-- ============================================================================
-- TABLE 3: Reviewers Lookup
-- ============================================================================
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'Reviewers')
BEGIN
    CREATE TABLE Reviewers (
        ReviewerID INT IDENTITY(1,1) PRIMARY KEY,
        ReviewerName NVARCHAR(255) UNIQUE NOT NULL,
        Email NVARCHAR(255),
        IsActive BIT DEFAULT 1
    )
END
GO

-- Insert Reviewer Values
DELETE FROM Reviewers
INSERT INTO Reviewers (ReviewerName, IsActive) VALUES
('Oliver T', 1),
('Guruprasath D', 1),
('Vignesh M', 1),
('Shivasubramanian K V', 1),
('Ganesh K', 1),
('Dhayanidhi Madhaiyan', 1),
('AHAMED FAHIM', 1),
('Harish S', 1),
('Dominic Xavier A', 1),
('Tawfeeq Hussain A', 1),
('HARISH VINAYAGAM B', 1),
('Abishek G', 1),
('Rahul Aravind', 1),
('P Surya Prakash', 1),
('Vigneshwaran S', 1),
('Ravisankar H', 1)
GO

-- ============================================================================
-- TABLE 4: Project Status Lookup
-- ============================================================================
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'ProjectStatus')
BEGIN
    CREATE TABLE ProjectStatus (
        StatusID INT IDENTITY(1,1) PRIMARY KEY,
        StatusName NVARCHAR(50) UNIQUE NOT NULL,
        Description NVARCHAR(500),
        IsActive BIT DEFAULT 1
    )
END
GO

-- Insert Status Values
DELETE FROM ProjectStatus
INSERT INTO ProjectStatus (StatusName, Description, IsActive) VALUES
('Reject', 'Project Rejected', 1),
('Approve', 'Project Approved', 1),
('Review', 'Project Under Review', 1)
GO

-- ============================================================================
-- TABLE 5: Main Project Log Table
-- ============================================================================
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'ProjectLogs')
BEGIN
    CREATE TABLE ProjectLogs (
        LogID BIGINT IDENTITY(1,1) PRIMARY KEY,
        CompletedDate DATE NOT NULL,
        ApplicationNumber NVARCHAR(100) NOT NULL,
        AccountName NVARCHAR(255) NOT NULL,
        ProjectCourtID INT NOT NULL,
        ReviewerID INT NOT NULL,
        ProjectStatusID INT NOT NULL,
        StartTime DATETIME NOT NULL,
        BreakTime INT DEFAULT 0,  -- in minutes
        EndTime DATETIME,
        TotalTime INT,  -- in minutes, calculated
        PartnerInstallerAccount NVARCHAR(255),
        ThirdPartySalesforce NVARCHAR(10),  -- YES/NO
        Comments NVARCHAR(MAX),
        IsNewLearning BIT DEFAULT 0,
        Content NVARCHAR(MAX),
        CreatedBy INT NOT NULL,
        CreatedDate DATETIME DEFAULT GETDATE(),
        ModifiedBy INT,
        ModifiedDate DATETIME,
        IsDeleted BIT DEFAULT 0,
        FOREIGN KEY (ProjectCourtID) REFERENCES ProjectCourt(ProjectCourtID),
        FOREIGN KEY (ReviewerID) REFERENCES Reviewers(ReviewerID),
        FOREIGN KEY (ProjectStatusID) REFERENCES ProjectStatus(StatusID),
        FOREIGN KEY (CreatedBy) REFERENCES Users(UserID)
    )
END
GO

-- ============================================================================
-- TABLE 6: API Integration Logs (for CRM/Excel sync)
-- ============================================================================
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'APIIntegrationLogs')
BEGIN
    CREATE TABLE APIIntegrationLogs (
        IntegrationLogID BIGINT IDENTITY(1,1) PRIMARY KEY,
        ProjectLogID BIGINT NOT NULL,
        IntegrationName NVARCHAR(100),  -- e.g., 'CRM', 'EXCEL', 'CUSTOM'
        RequestData NVARCHAR(MAX),
        ResponseData NVARCHAR(MAX),
        HttpStatusCode INT,
        ErrorMessage NVARCHAR(MAX),
        CreatedDate DATETIME DEFAULT GETDATE(),
        FOREIGN KEY (ProjectLogID) REFERENCES ProjectLogs(LogID)
    )
END
GO

-- ============================================================================
-- TABLE 7: Audit Log (for compliance and tracking)
-- ============================================================================
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'AuditLog')
BEGIN
    CREATE TABLE AuditLog (
        AuditLogID BIGINT IDENTITY(1,1) PRIMARY KEY,
        TableName NVARCHAR(100),
        RecordID BIGINT,
        Action NVARCHAR(50),  -- INSERT, UPDATE, DELETE
        OldValues NVARCHAR(MAX),
        NewValues NVARCHAR(MAX),
        ChangedBy INT,
        ChangedDate DATETIME DEFAULT GETDATE(),
        FOREIGN KEY (ChangedBy) REFERENCES Users(UserID)
    )
END
GO

-- ============================================================================
-- STORED PROCEDURES
-- ============================================================================

-- SP 1: Insert/Update Project Log
IF EXISTS (SELECT * FROM sys.objects WHERE type = 'P' AND name = 'SP_InsertUpdateProjectLog')
    DROP PROCEDURE SP_InsertUpdateProjectLog
GO

CREATE PROCEDURE SP_InsertUpdateProjectLog
    @LogID BIGINT = NULL OUTPUT,
    @CompletedDate DATE,
    @ApplicationNumber NVARCHAR(100),
    @AccountName NVARCHAR(255),
    @ProjectCourtID INT,
    @ReviewerID INT,
    @ProjectStatusID INT,
    @StartTime DATETIME,
    @BreakTime INT,
    @EndTime DATETIME,
    @PartnerInstallerAccount NVARCHAR(255),
    @ThirdPartySalesforce NVARCHAR(10),
    @Comments NVARCHAR(MAX),
    @IsNewLearning BIT,
    @Content NVARCHAR(MAX),
    @CreatedBy INT,
    @IsUpdate BIT = 0
AS
BEGIN
    BEGIN TRY
        IF @IsUpdate = 0
        BEGIN
            -- INSERT new record
            INSERT INTO ProjectLogs (
                CompletedDate, ApplicationNumber, AccountName, ProjectCourtID,
                ReviewerID, ProjectStatusID, StartTime, BreakTime, EndTime,
                TotalTime, PartnerInstallerAccount, ThirdPartySalesforce,
                Comments, IsNewLearning, Content, CreatedBy, CreatedDate
            )
            VALUES (
                @CompletedDate, @ApplicationNumber, @AccountName, @ProjectCourtID,
                @ReviewerID, @ProjectStatusID, @StartTime, @BreakTime, @EndTime,
                DATEDIFF(MINUTE, @StartTime, @EndTime) - ISNULL(@BreakTime, 0),
                @PartnerInstallerAccount, @ThirdPartySalesforce,
                @Comments, @IsNewLearning, @Content, @CreatedBy, GETDATE()
            )
            SET @LogID = SCOPE_IDENTITY()
        END
        ELSE
        BEGIN
            -- UPDATE existing record
            UPDATE ProjectLogs
            SET
                CompletedDate = @CompletedDate,
                ApplicationNumber = @ApplicationNumber,
                AccountName = @AccountName,
                ProjectCourtID = @ProjectCourtID,
                ReviewerID = @ReviewerID,
                ProjectStatusID = @ProjectStatusID,
                StartTime = @StartTime,
                BreakTime = @BreakTime,
                EndTime = @EndTime,
                TotalTime = DATEDIFF(MINUTE, @StartTime, @EndTime) - ISNULL(@BreakTime, 0),
                PartnerInstallerAccount = @PartnerInstallerAccount,
                ThirdPartySalesforce = @ThirdPartySalesforce,
                Comments = @Comments,
                IsNewLearning = @IsNewLearning,
                Content = @Content,
                ModifiedBy = @CreatedBy,
                ModifiedDate = GETDATE()
            WHERE LogID = @LogID
        END
        RETURN 0
    END TRY
    BEGIN CATCH
        RETURN -1
    END CATCH
END
GO

-- SP 2: Get Project Log by ID
IF EXISTS (SELECT * FROM sys.objects WHERE type = 'P' AND name = 'SP_GetProjectLogByID')
    DROP PROCEDURE SP_GetProjectLogByID
GO

CREATE PROCEDURE SP_GetProjectLogByID
    @LogID BIGINT
AS
BEGIN
    SELECT 
        pl.LogID,
        pl.CompletedDate,
        pl.ApplicationNumber,
        pl.AccountName,
        pc.CourtName AS ProjectCourt,
        r.ReviewerName AS ReviewedBy,
        ps.StatusName AS ProjectStatus,
        pl.StartTime,
        pl.BreakTime,
        pl.EndTime,
        pl.TotalTime,
        pl.PartnerInstallerAccount,
        pl.ThirdPartySalesforce,
        pl.Comments,
        pl.IsNewLearning,
        pl.Content,
        u.FullName AS CreatedByName,
        pl.CreatedDate,
        pl.ModifiedDate
    FROM ProjectLogs pl
    LEFT JOIN ProjectCourt pc ON pl.ProjectCourtID = pc.ProjectCourtID
    LEFT JOIN Reviewers r ON pl.ReviewerID = r.ReviewerID
    LEFT JOIN ProjectStatus ps ON pl.ProjectStatusID = ps.StatusID
    LEFT JOIN Users u ON pl.CreatedBy = u.UserID
    WHERE pl.LogID = @LogID AND pl.IsDeleted = 0
END
GO

-- SP 3: Get All Project Logs (with filters)
IF EXISTS (SELECT * FROM sys.objects WHERE type = 'P' AND name = 'SP_GetProjectLogs')
    DROP PROCEDURE SP_GetProjectLogs
GO

CREATE PROCEDURE SP_GetProjectLogs
    @StartDate DATE = NULL,
    @EndDate DATE = NULL,
    @UserID INT = NULL,
    @ProjectCourtID INT = NULL
AS
BEGIN
    SELECT 
        pl.LogID,
        pl.CompletedDate,
        pl.ApplicationNumber,
        pl.AccountName,
        pc.CourtName AS ProjectCourt,
        r.ReviewerName AS ReviewedBy,
        ps.StatusName AS ProjectStatus,
        pl.StartTime,
        pl.EndTime,
        pl.TotalTime,
        pl.ThirdPartySalesforce,
        u.FullName AS CreatedByName,
        pl.CreatedDate
    FROM ProjectLogs pl
    LEFT JOIN ProjectCourt pc ON pl.ProjectCourtID = pc.ProjectCourtID
    LEFT JOIN Reviewers r ON pl.ReviewerID = r.ReviewerID
    LEFT JOIN ProjectStatus ps ON pl.ProjectStatusID = ps.StatusID
    LEFT JOIN Users u ON pl.CreatedBy = u.UserID
    WHERE pl.IsDeleted = 0
        AND (@StartDate IS NULL OR pl.CompletedDate >= @StartDate)
        AND (@EndDate IS NULL OR pl.CompletedDate <= @EndDate)
        AND (@UserID IS NULL OR pl.CreatedBy = @UserID)
        AND (@ProjectCourtID IS NULL OR pl.ProjectCourtID = @ProjectCourtID)
    ORDER BY pl.CreatedDate DESC
END
GO

-- SP 4: Get Lookup Data
IF EXISTS (SELECT * FROM sys.objects WHERE type = 'P' AND name = 'SP_GetLookupData')
    DROP PROCEDURE SP_GetLookupData
GO

CREATE PROCEDURE SP_GetLookupData
    @DataType NVARCHAR(50)  -- 'COURTS', 'REVIEWERS', 'STATUS'
AS
BEGIN
    IF @DataType = 'COURTS'
        SELECT ProjectCourtID AS ID, CourtName AS Name FROM ProjectCourt WHERE IsActive = 1 ORDER BY CourtName
    ELSE IF @DataType = 'REVIEWERS'
        SELECT ReviewerID AS ID, ReviewerName AS Name FROM Reviewers WHERE IsActive = 1 ORDER BY ReviewerName
    ELSE IF @DataType = 'STATUS'
        SELECT StatusID AS ID, StatusName AS Name FROM ProjectStatus WHERE IsActive = 1 ORDER BY StatusName
END
GO

-- SP 5: Delete Project Log (Soft Delete)
IF EXISTS (SELECT * FROM sys.objects WHERE type = 'P' AND name = 'SP_DeleteProjectLog')
    DROP PROCEDURE SP_DeleteProjectLog
GO

CREATE PROCEDURE SP_DeleteProjectLog
    @LogID BIGINT,
    @DeletedBy INT
AS
BEGIN
    UPDATE ProjectLogs
    SET IsDeleted = 1, ModifiedBy = @DeletedBy, ModifiedDate = GETDATE()
    WHERE LogID = @LogID
    RETURN 0
END
GO

-- ============================================================================
-- INDEXES (for performance)
-- ============================================================================
IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name = 'IX_ProjectLogs_CreatedDate')
    CREATE INDEX IX_ProjectLogs_CreatedDate ON ProjectLogs(CreatedDate DESC)
GO

IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name = 'IX_ProjectLogs_CompletedDate')
    CREATE INDEX IX_ProjectLogs_CompletedDate ON ProjectLogs(CompletedDate DESC)
GO

IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name = 'IX_ProjectLogs_CreatedBy')
    CREATE INDEX IX_ProjectLogs_CreatedBy ON ProjectLogs(CreatedBy)
GO

IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name = 'IX_ProjectLogs_ApplicationNumber')
    CREATE INDEX IX_ProjectLogs_ApplicationNumber ON ProjectLogs(ApplicationNumber)
GO

-- ============================================================================
-- INSERT DEFAULT ADMIN USER (for initial testing)
-- ============================================================================
IF NOT EXISTS (SELECT * FROM Users WHERE DomainUsername = 'admin')
BEGIN
    INSERT INTO Users (DomainUsername, FullName, Email, IsActive)
    VALUES ('admin', 'Administrator', 'admin@independentengineering.com', 1)
END
GO

-- ============================================================================
-- VERIFICATION
-- ============================================================================
PRINT 'Database setup completed successfully!'
PRINT 'Tables created:'
PRINT '- Users'
PRINT '- ProjectCourt'
PRINT '- Reviewers'
PRINT '- ProjectStatus'
PRINT '- ProjectLogs (Main table)'
PRINT '- APIIntegrationLogs'
PRINT '- AuditLog'
PRINT ''
PRINT 'Lookup data populated for:'
PRINT '- ProjectCourt (3 options)'
PRINT '- Reviewers (16 reviewers)'
PRINT '- ProjectStatus (3 statuses)'
GO
