const Joi = require('joi');

const landCoordinatesSchema = Joi.object({
    coordinates: Joi.array()
        .items(Joi.object({
            lat: Joi.number().required(),
            lng: Joi.number().required()
        }))
        .required()
        .min(3) // At least 3 points for a polygon
});

const landParcelSchema = Joi.object({
    name: Joi.string().min(1).required(),
    coordinates: landCoordinatesSchema,
    crop_type: Joi.string().optional(),
});

const userSchema = Joi.object({
    email: Joi.string().email().required(),
    password: Joi.string().min(6).required(),
    name: Joi.string().optional(),
    phone: Joi.string().optional(),
});

const registrationSchema = Joi.object({
    email: Joi.string().email().required(),
    password: Joi.string().min(6).required(),
    name: Joi.string().min(1).required(),
    phone: Joi.string().optional(),
    location: Joi.string().optional(),
    farm_size: Joi.number().positive().optional(),
    primary_crop_types: Joi.array().items(Joi.string()).optional(),
});

const loginSchema = Joi.object({
    email: Joi.string().email().required(),
    password: Joi.string().min(6).required(),
});

const analysisRequestSchema = Joi.object({
    land_id: Joi.string().guid({ version: 'uuidv4' }).required(),
    farmer_id: Joi.string().guid({ version: 'uuidv4' }).required(),
});

// Validation middleware functions
const validateRegistration = (req, res, next) => {
    const { error } = registrationSchema.validate(req.body);
    if (error) {
        return res.status(400).json({ error: error.details[0].message });
    }
    next();
};

const validateLogin = (req, res, next) => {
    const { error } = loginSchema.validate(req.body);
    if (error) {
        return res.status(400).json({ error: error.details[0].message });
    }
    next();
};

const validateLandParcel = (req, res, next) => {
    const { error } = landParcelSchema.validate(req.body);
    if (error) {
        return res.status(400).json({ error: error.details[0].message });
    }
    next();
};

module.exports = {
    landParcelSchema,
    userSchema,
    registrationSchema,
    loginSchema,
    analysisRequestSchema,
    validateRegistration,
    validateLogin,
    validateLandParcel,
};