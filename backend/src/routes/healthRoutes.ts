import { Router } from 'express';
import { getHealth, getHome } from '../controllers/healthController';

const router = Router();

router.get('/health', getHealth);
router.get('/', getHome);

export default router;