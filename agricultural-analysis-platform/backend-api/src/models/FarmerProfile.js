const { Model, DataTypes } = require('sequelize');
const sequelize = require('../config/database');

const FarmerProfile = sequelize.define('FarmerProfile', {
    farmer_id: {
        type: DataTypes.UUID,
        primaryKey: true,
        allowNull: false,
        defaultValue: DataTypes.UUIDV4,
    },
    user_id: {
        type: DataTypes.UUID,
        allowNull: false,
        references: {
            model: 'users',
            key: 'user_id',
        },
    },
    location: {
        type: DataTypes.STRING,
        allowNull: true,
    },
    farm_size: {
        type: DataTypes.FLOAT,
        allowNull: true,
    },
    primary_crop_types: {
        type: DataTypes.ARRAY(DataTypes.STRING),
        allowNull: true,
    },
}, {
    timestamps: true,
    createdAt: 'created_at',
    updatedAt: 'updated_at',
});

// Associations
FarmerProfile.associate = (models) => {
    FarmerProfile.belongsTo(models.User, {
        foreignKey: 'user_id',
        as: 'user',
    });
};

module.exports = FarmerProfile;