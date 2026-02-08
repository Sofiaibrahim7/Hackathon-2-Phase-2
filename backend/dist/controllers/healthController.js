"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.getHome = exports.getHealth = void 0;
const getHealth = (req, res) => {
    res.status(200).json({
        status: 'OK',
        message: 'Server is running',
        timestamp: new Date().toISOString(),
        uptime: process.uptime()
    });
};
exports.getHealth = getHealth;
const getHome = (req, res) => {
    res.status(200).json({
        message: 'Welcome to the Todo App Server!',
        routes: {
            health: '/health'
        }
    });
};
exports.getHome = getHome;
//# sourceMappingURL=healthController.js.map