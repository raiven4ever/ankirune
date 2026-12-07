(function () {
    const root = document.getElementById("ankirune");
    if (!root) return;
    if (window.ankiruneCleanup) window.ankiruneCleanup();

    const plan = root.querySelector("template").content.firstElementChild;
    const panel = root.querySelector(".interaction");
    const state = root.querySelector(".state");
    const steps = Array.from(plan.children).filter(node => node.tagName === "ARTICLE");
    const recall = plan.dataset.kind === "recall";
    const total = recall ? 1 : steps.length;
    const front = root.dataset.side === "front";
    const key = "ankirune-review";
    const id = root.dataset.id;
    let record = {id, answers: [], elapsed: 0, running: null, timed: true};
    let token = 0;
    let accepting = false;

    function save() {
        window.ankiruneRecord = record;
        try { sessionStorage.setItem(key, JSON.stringify(record)); } catch (_) {}
    }

    if (front) {
        save();
    } else {
        let previous = window.ankiruneRecord;
        if (!previous || previous.id !== id) {
            try { previous = JSON.parse(sessionStorage.getItem(key)); } catch (_) {}
        }
        if (previous && previous.id === id) record = previous;
        else record.timed = false;
    }

    function pause() {
        if (record.running !== null) {
            const elapsed = Date.now() - record.running;
            if (elapsed < 0) record.timed = false;
            else record.elapsed += elapsed;
            record.running = null;
        }
        save();
    }

    function resume() {
        if (accepting && !document.hidden && record.running === null) {
            record.running = Date.now();
            save();
        }
    }

    function visibility() {
        if (document.hidden) pause();
        else resume();
    }

    document.addEventListener("visibilitychange", visibility);
    window.ankiruneCleanup = function () {
        token++;
        document.removeEventListener("visibilitychange", visibility);
        if (front) pause();
        window.ankiruneCleanup = null;
    };

    async function ready(callback) {
        const version = ++token;
        try {
            const math = window.MathJax;
            if (math && math.startup && math.startup.promise) await math.startup.promise;
            if (math && math.typesetPromise && root.isConnected) {
                await math.typesetPromise([root]);
            }
            const images = Array.from(root.querySelectorAll("img"));
            await Promise.all(images.map(img => img.decode ? img.decode().catch(() => {}) : null));
        } catch (_) {
            record.timed = false;
        }
        if (root.isConnected && token === version && callback) callback();
    }

    function section(parent, className, source) {
        const node = document.createElement("div");
        node.className = className;
        if (source) node.innerHTML = source.innerHTML;
        parent.appendChild(node);
        return node;
    }

    function button(parent, label, handler) {
        const node = document.createElement("button");
        node.type = "button";
        node.textContent = label;
        node.onclick = event => {
            event.stopPropagation();
            handler();
        };
        parent.appendChild(node);
        return node;
    }

    const named = new Map();
    let latestEntry;
    function clearMath(node) {
        if (window.MathJax && window.MathJax.typesetClear) window.MathJax.typesetClear([node]);
    }

    function apply(group) {
        if (!group) return;
        for (const update of group.children) {
            const name = update.dataset.key;
            const entry = named.get(name);
            switch (update.dataset.action) {
                case "clear":
                    named.clear();
                    clearMath(state);
                    state.replaceChildren();
                    latestEntry = null;
                    break;
                case "remove":
                    if (entry) {
                        clearMath(entry);
                        entry.remove();
                    }
                    named.delete(name);
                    break;
                case "reveal":
                    if (entry) {
                        clearMath(entry);
                        entry.innerHTML = update.innerHTML;
                        latestEntry = entry;
                    }
                    else {
                        const node = section(state, "entry", update);
                        latestEntry = node;
                        if (name !== undefined) named.set(name, node);
                    }
                    break;
            }
        }
    }

    function summary() {
        const correct = record.answers.filter(answer => answer === 0).length;
        const mean = record.timed ? record.elapsed / total / 1000 : null;
        let rating = "Good";
        if (correct < total) rating = "Again";
        else if (mean !== null && mean <= Number(plan.dataset.easy)) rating = "Easy";
        else if (mean !== null && mean > Number(plan.dataset.good)) rating = "Hard";
        const time = mean === null ? "" : " · " + mean.toFixed(1) + " s per answer";
        section(panel, "result").textContent = correct + "/" + total + " correct" + time;
        section(panel, "rating").textContent = "Suggested rating: " + rating;
        if (front) section(panel, "hint").textContent = "Use Show Answer to rate this card.";
    }

    function ask(index) {
        const step = steps[index];
        clearMath(panel);
        panel.replaceChildren();
        if (total > 1) section(panel, "progress").textContent = "Step " + (index + 1) + " of " + total;
        section(panel, "question", step.querySelector(".ask"));
        const options = Array.from(step.querySelector(".choices").children);
        const order = options.map((_, i) => i);
        for (let i = order.length - 1; i > 0; --i) {
            const j = Math.floor(Math.random() * (i + 1));
            [order[i], order[j]] = [order[j], order[i]];
        }
        const buttons = order.map(choice => {
            const node = button(panel, "", () => {
                if (!accepting || record.answers.length !== index) return;
                accepting = false;
                pause();
                record.answers.push(choice);
                save();
                for (const option of buttons) {
                    clearMath(option);
                    option.remove();
                }
                const feedback = section(panel, "feedback");
                feedback.textContent = choice === 0 ? "Correct." : "Incorrect. Correct answer:";
                section(feedback, "correction", options[0]);
                section(feedback, "explanation", step.querySelector(".explanation"));
                apply(step.querySelector(".updates"));
                if (index + 1 < total) button(panel, "Continue", () => ask(index + 1));
                else summary();
                ready(() => {
                    if (latestEntry && state.contains(latestEntry)) {
                        state.scrollTop = latestEntry.offsetTop + latestEntry.offsetHeight - state.clientHeight;
                    }
                    panel.scrollIntoView({block: "nearest"});
                });
            });
            node.innerHTML = options[choice].innerHTML;
            node.disabled = true;
            return node;
        });
        ready(() => {
            buttons.forEach(node => { node.disabled = false; });
            if (index > 0) panel.scrollIntoView({block: "start"});
            accepting = true;
            resume();
        });
    }

    apply(plan.querySelector(".initial"));
    if (front) {
        if (recall) ready(() => { accepting = true; resume(); });
        else ask(0);
    } else {
        if (recall && record.running === null && !record.elapsed) record.timed = false;
        pause();
        if (recall) {
            section(panel, "answer", plan.querySelector(".answer"));
            if (record.answers.length) summary();
            else {
                const assessment = section(panel, "assessment");
                assessment.textContent = "Did you recall the answer?";
                for (const [i, label] of ["Yes", "No"].entries()) {
                    button(assessment, label, () => {
                        record.answers = [i];
                        save();
                        assessment.remove();
                        summary();
                    });
                }
            }
        } else {
            record.answers.forEach((_, i) => apply(steps[i].querySelector(".updates")));
            if (record.answers.length === total) {
                root.prepend(panel);
                summary();
            }
            else {
                section(panel, "result").textContent = record.answers.length + "/" + total + " answered";
                const step = steps[record.answers.length];
                section(panel, "question", step.querySelector(".ask"));
                section(panel, "hint").textContent = "Correct answer";
                section(panel, "correction", step.querySelector(".choices").firstElementChild);
            }
        }
        ready();
    }
})();
