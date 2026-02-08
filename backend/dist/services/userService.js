"use strict";
var __importDefault = (this && this.__importDefault) || function (mod) {
    return (mod && mod.__esModule) ? mod : { "default": mod };
};
Object.defineProperty(exports, "__esModule", { value: true });
exports.validateUserPassword = exports.findUserById = exports.findUserByUsername = void 0;
const User_1 = require("../models/User");
const bcryptjs_1 = __importDefault(require("bcryptjs"));
const findUserByUsername = (username) => {
    return User_1.usersDb.find(user => user.username === username);
};
exports.findUserByUsername = findUserByUsername;
const findUserById = (id) => {
    return User_1.usersDb.find(user => user.id === id);
};
exports.findUserById = findUserById;
const validateUserPassword = async (user, password) => {
    return await bcryptjs_1.default.compare(password, user.password_hash);
};
exports.validateUserPassword = validateUserPassword;
//# sourceMappingURL=userService.js.map