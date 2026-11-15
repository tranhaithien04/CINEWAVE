import { Router } from "express";

import * as chatController from "../controllers/chat.controller.js";

export const chatRouter = Router();

chatRouter.post("/", chatController.ask);
