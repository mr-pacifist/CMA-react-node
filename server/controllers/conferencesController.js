const dbConnection = require("../utils/postgresDBPool");
const AppError = require("../utils/appError");
const catchAsync = require("../utils/catchAsync");
const crypto = require("crypto");

module.exports.createConference = catchAsync(async (req, res, next) => {
  const { title, topic, description, deadline } = req.body;
  const { startDate, endDate } = deadline;
  const id = crypto.randomUUID();
  const createdOn = new Date().toISOString();
  // Validate dates
  const start = new Date(startDate);
  const end = new Date(endDate);

  if (isNaN(start.getTime()) || isNaN(end.getTime())) {
    return res.status(400).json({ status: "error", message: "Invalid date format" });
  }

  // Convert to ISO strings for PostgreSQL
  const startISO = start.toISOString();
  const endISO = end.toISOString();
  const result = await dbConnection.query(
  `INSERT INTO conferences 
    (title, topic, description, createdOn, deadlineStartDate, deadlineEndDate, id) 
   VALUES ($1, $2, $3, $4, $5, $6, $7) RETURNING id`,
  [title, topic, description, createdOn, startISO, endISO, id]
);

  if (result.rowCount === 0) {
    return next(new AppError("Failed to create conference", 500));
  }

  const conferenceId = result.rows[0].id;

  return res.status(201).json({
    success: true,
    message: "Conference created successfully",
    conference: {
      id: conferenceId,
      title,
      topic,
      description,
      createdOn,
      deadline: { startDate, endDate },
    },
  });
});
module.exports.editConference = catchAsync(async (req, res, next) => {
  const { id, title, topic, description, deadline } = req.body;
  const { startDate, endDate } = deadline;

  const result = await dbConnection.query(
    `UPDATE conferences 
     SET title = $1, topic = $2, description = $3, deadlineStartDate = $4, deadlineEndDate = $5 
     WHERE id = $6`,
    [title, topic, description, startDate, endDate, id]
  );

  if (result.rowCount === 0) {
    return next(new AppError("Failed to update conference", 500));
  }
  return res.status(200).json({
    success: true,
    message: "Conference updated successfully",
    conference: {
      id,
      title,
      topic,
      description,
      deadline: { startDate, endDate },
    },
  });
});
module.exports.deleteConference = catchAsync(async (req, res, next) => {
  const { id } = req.params;

  const result = await dbConnection.query(
    `DELETE FROM conferences WHERE id = $1`,
    [id]
  );

  if (result.rowCount === 0) {
    return next(new AppError("Failed to delete conference", 500));
  }
  return res.status(200).json({
    success: true,
    message: "Conference deleted successfully",
  });
});
module.exports.getAllConferences = catchAsync(async (req, res, next) => {
  const { rows: conferences } = await dbConnection.query(`SELECT * FROM conferences`);

  return res.status(200).json({
    success: true,
    conferences: conferences.map((conference) => ({
      ...conference,
      deadline: {
        startDate: conference.deadlinestartdate,
        endDate: conference.deadlineenddate,
      },
    })),
  });
});
