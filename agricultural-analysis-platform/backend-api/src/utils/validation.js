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

const analysisRequestSchema = Joi.object({
    land_id: Joi.string().guid({ version: 'uuidv4' }).required(),
    farmer_id: Joi.string().guid({ version: 'uuidv4' }).required(),
});

module.exports = {
    landParcelSchema,
    userSchema,
    analysisRequestSchema,
};