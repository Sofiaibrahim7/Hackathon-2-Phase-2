import { User } from '../models/User';
export declare const findUserByUsername: (username: string) => User | undefined;
export declare const findUserById: (id: string) => User | undefined;
export declare const validateUserPassword: (user: User, password: string) => Promise<boolean>;
//# sourceMappingURL=userService.d.ts.map