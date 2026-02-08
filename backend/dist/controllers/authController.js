"use strict";
var __importDefault = (this && this.__importDefault) || function (mod) {
    return (mod && mod.__esModule) ? mod : { "default": mod };
};
Object.defineProperty(exports, "__esModule", { value: true });
exports.validateToken = exports.login = void 0;
const jsonwebtoken_1 = __importDefault(require("jsonwebtoken"));
const userService_1 = require("../services/userService");
const JWT_SECRET = process.env.JWT_SECRET || 'fallback_jwt_secret_for_testing';
const login = async (req, res) => {
    try {
        const { username, password } = req.body;
        if (!username || !password) {
            return res.status(422).json({ detail: 'Username and password are required' });
        }
        const user = (0, userService_1.findUserByUsername)(username);
        if (!user) {
            return res.status(401).json({ detail: 'Authentication failed' });
        }
        const isValidPassword = await (0, userService_1.validateUserPassword)(user, password);
        if (!isValidPassword) {
            return res.status(401).json({ detail: 'Authentication failed' });
        }
        const token = jsonwebtoken_1.default.sign({ userId: user.id, username: user.username }, JWT_SECRET, { expiresIn: '24h' });
        res.status(200).json({
            access_token: token,
            token_type: 'bearer'
        });
    }
    catch (error) {
        console.error('Error during login:', error);
        res.status(500).json({ detail: 'Internal server error' });
    }
};
exports.login = login;
const validateToken = async (req, res) => {
    try {
        const authHeader = req.headers['authorization'];
        const token = authHeader && authHeader.split(' ')[1];
        if (!token) {
            return res.status(401).json({ detail: 'Access token required' });
        }
        try {
            const decoded = jsonwebtoken_1.default.verify(token, JWT_SECRET);
            res.status(200).json({
                user_id: decoded.userId,
                username: decoded.username
            });
        }
        catch (verifyError) {
            return res.status(401).json({ detail: 'Invalid or expired token' });
        }
    }
    catch (error) {
        console.error('Error during token validation:', error);
        res.status(500).json({ detail: 'Internal server error' });
    }
};
exports.validateToken = validateToken;
//# sourceMappingURL=authController.js.map