import psycopg2

DB_CONFIG = {
    'user': "postgres",
    'password': "1234",
    'host': "localhost",
    'port': 5432,
    'dbname': "upworkcms",
}

TABLES = {
    'users': """
    CREATE TABLE IF NOT EXISTS users (
        id VARCHAR(255) PRIMARY KEY,
        email VARCHAR(255) UNIQUE,
        password VARCHAR(255),
        roleType VARCHAR(50)
    );
    """,
    'authorUsers': """
    CREATE TABLE IF NOT EXISTS authorUsers (
        authorId VARCHAR(255) PRIMARY KEY,
        firstName VARCHAR(255),
        lastName VARCHAR(255),
        email VARCHAR(255) UNIQUE,
        phone VARCHAR(255),
        academicInterest VARCHAR(255),
        affiliation VARCHAR(255),
        program VARCHAR(50),
        supervisor VARCHAR(255),
        myStatus VARCHAR(50),
        actualState INT,
        paperUpdated BOOLEAN,
        FOREIGN KEY (authorId) REFERENCES users(id) ON DELETE CASCADE
    );
    """,
    'reviewerUsers': """
    CREATE TABLE IF NOT EXISTS reviewerUsers (
        reviewerId VARCHAR(255) PRIMARY KEY,
        firstName VARCHAR(255),
        lastName VARCHAR(255),
        email VARCHAR(255),
        phone VARCHAR(255),
        academicInterest VARCHAR(255),
        affiliation VARCHAR(255),
        reviewCapacity INT,
        FOREIGN KEY (reviewerId) REFERENCES users(id) ON DELETE CASCADE
    );
    """,
    "conferences": """
    CREATE TABLE IF NOT EXISTS conferences (
        id VARCHAR(255) PRIMARY KEY,
        title VARCHAR(255),
        topic VARCHAR(255),
        description TEXT,
        createdOn TIMESTAMP,
        deadlineStartDate TIMESTAMP,
        deadlineEndDate TIMESTAMP
    );
    """,
    "abstracts": """
    CREATE TABLE IF NOT EXISTS abstracts (
        id SERIAL PRIMARY KEY,
        abstract TEXT,
        abstractApproved BOOLEAN,
        abstractUpdated BOOLEAN
    );
    """,
    "submittedPapers": """
    CREATE TABLE IF NOT EXISTS submittedPapers (
        id SERIAL PRIMARY KEY,
        fileId VARCHAR(255),
        abstractId INT,
        conferenceId VARCHAR(255),
        paperUpdateRequest BOOLEAN,
        assignedReviewers TEXT,
        finalResult VARCHAR(50),
        correspondingAuthorId VARCHAR(255),
        adminResponseMade BOOLEAN,
        authors TEXT,
        academicInterest TEXT,
        note TEXT,
        FOREIGN KEY (conferenceId) REFERENCES conferences(id) ON DELETE CASCADE,
        FOREIGN KEY (abstractId) REFERENCES abstracts(id) ON DELETE CASCADE,
        FOREIGN KEY (correspondingAuthorId) REFERENCES authorUsers(authorId) ON DELETE CASCADE
    );
    """,
    "reviews": """
    CREATE TABLE IF NOT EXISTS reviews (
        reviewerId VARCHAR(255),
        paperId INT,
        recommendation VARCHAR(255),
        academicQuality INT,
        academicQualityComment VARCHAR(255),
        contribution INT,
        contributionComment VARCHAR(255),
        language INT,
        languageComment VARCHAR(255),
        literatureReviewAndBibliography INT,
        literatureReviewAndBibliographyComment VARCHAR(255),
        commentsForOrganizingCommittee TEXT,
        novelty INT,
        noveltyComment VARCHAR(255),
        styleAndFormat INT,
        styleAndFormatComment VARCHAR(255),
        summary TEXT,
        topic INT,
        topicComment VARCHAR(255),
        verificationOfResults INT,
        verificationOfResultsComment VARCHAR(255),
        PRIMARY KEY (reviewerId, paperId),
        FOREIGN KEY (reviewerId) REFERENCES reviewerUsers(reviewerId) ON DELETE CASCADE,
        FOREIGN KEY (paperId) REFERENCES submittedPapers(id) ON DELETE CASCADE
    );
    """

    # Add remaining tables in proper order
    # conferences, abstracts, submittedPapers, reviews ...
}

connection = None
cursor = None

try:
    connection = psycopg2.connect(**DB_CONFIG)
    cursor = connection.cursor()
    print("✅ Connected to Render DB successfully", flush=True)

    cursor.execute("SELECT table_name FROM information_schema.tables WHERE table_schema='public';")
    tables = cursor.fetchall()
    print("Existing tables:", [t[0] for t in tables], flush=True)

    for table_name, ddl in TABLES.items():
        try:
            print(f"Creating table {table_name}...", flush=True)
            cursor.execute(ddl)
            connection.commit()
            print(f"Table {table_name} created successfully.", flush=True)
        except Exception as err:
            connection.rollback()
            print(f"Error creating table {table_name}: {err}", flush=True)

except Exception as err:
    print(f"❌ Database connection error: {err}", flush=True)

finally:
    if cursor is not None:
        cursor.close()
    if connection is not None:
        connection.close()
    print("Database connection closed.", flush=True)
