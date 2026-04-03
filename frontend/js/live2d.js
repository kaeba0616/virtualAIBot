class Live2DManager {
    constructor(canvasId) {
        this.canvas = document.getElementById(canvasId);
        this.app = null;
        this.model = null;
        this.currentExpression = "neutral";
    }

    async init(modelPath) {
        this.app = new PIXI.Application({
            view: this.canvas,
            transparent: true,
            autoStart: true,
            resizeTo: window,
        });

        if (!modelPath) {
            console.log("No Live2D model configured, running in text-only mode");
            return;
        }

        try {
            this.model = await PIXI.live2d.Live2DModel.from(modelPath);

            this.model.anchor.set(0.5, 0.5);
            this.model.position.set(
                this.app.screen.width / 2,
                this.app.screen.height / 2
            );

            const scale = Math.min(
                this.app.screen.width / this.model.width,
                this.app.screen.height / this.model.height
            ) * 0.8;
            this.model.scale.set(scale);

            this.app.stage.addChild(this.model);

            // 마우스 추적 (눈이 커서를 따라감)
            this.app.stage.interactive = true;
            this.app.stage.on("pointermove", (e) => {
                if (this.model) {
                    this.model.focus(e.data.global.x, e.data.global.y);
                }
            });

            console.log("Live2D model loaded successfully");
        } catch (err) {
            console.warn("Failed to load Live2D model:", err.message);
        }
    }

    setExpression(expression) {
        if (!this.model) return;
        this.currentExpression = expression;

        // Live2D 파라미터를 직접 조작
        const params = this.model.internalModel?.coreModel;
        if (!params) return;

        try {
            if (expression.mouth_form !== undefined) {
                params.setParameterValueById?.("ParamMouthForm", expression.mouth_form);
            }
            if (expression.eye_open !== undefined) {
                params.setParameterValueById?.("ParamEyeLOpen", expression.eye_open);
                params.setParameterValueById?.("ParamEyeROpen", expression.eye_open);
            }
            if (expression.brow_y !== undefined) {
                params.setParameterValueById?.("ParamBrowLY", expression.brow_y);
                params.setParameterValueById?.("ParamBrowRY", expression.brow_y);
            }
        } catch (e) {
            // 모델에 해당 파라미터가 없을 수 있음
        }
    }

    setMouthOpen(value) {
        if (!this.model) return;
        try {
            const params = this.model.internalModel?.coreModel;
            if (params) {
                params.setParameterValueById?.("ParamMouthOpenY", value);
            }
        } catch (e) {
            // ignore
        }
    }

    playMotion(group, index = 0) {
        if (!this.model) return;
        try {
            this.model.motion(group, index);
        } catch (e) {
            // 모션이 없을 수 있음
        }
    }
}
