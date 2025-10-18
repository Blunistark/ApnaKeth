const { Model, DataTypes } = require('sequelize');
const sequelize = require('../config/database');

const LandParcel = sequelize.define('LandParcel', {
    land_id: {
        type: DataTypes.UUID,
        primaryKey: true,
        defaultValue: DataTypes.UUIDV4,
    },
    farmer_id: {
        type: DataTypes.UUID,
        allowNull: false,
        references: {
            model: 'FarmerProfiles',
            key: 'farmer_id',
        },
    },
    name: {
        type: DataTypes.STRING,
        allowNull: false,
    },
    coordinates: {
        type: DataTypes.JSONB,
        allowNull: false,
    },
    polygon_boundary: {
        type: DataTypes.GEOMETRY,
        allowNull: false,
    },
    area: {
        type: DataTypes.FLOAT,
        allowNull: false,
    },
    crop_type: {
        type: DataTypes.STRING,
        allowNull: true,
    },
    registration_date: {
        type: DataTypes.DATE,
        defaultValue: DataTypes.NOW,
    },
    is_active: {
        type: DataTypes.BOOLEAN,
        defaultValue: true,
    },
}, {
    timestamps: true,
    tableName: 'land_parcels',
});

module.exports = LandParcel;