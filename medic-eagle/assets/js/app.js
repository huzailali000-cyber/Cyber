const state = {
	currentSubjectKey: "eng",
	currentIndex: 0,
	shuffled: false,
	answers: [],
	order: [],
};

const subjects = {
	eng: {
		title: "English",
		questions: [
			{
				q: "Select the correct synonym for ‘Astute’.",
				options: ["Clever", "Lazy", "Clumsy", "Naive"],
				answer: 0,
				explain: "Astute means shrewd or clever in understanding situations quickly.",
			},
			{
				q: "Identify the correctly punctuated sentence.",
				options: [
					"However I tried I couldn’t solve it.",
					"However, I tried I couldn’t solve it.",
					"However I tried, I couldn’t solve it.",
					"However, I tried, I couldn’t solve it.",
				],
				answer: 2,
				explain: "Introductory clause ‘However’ needs a comma; a comma after the dependent clause is correct here.",
			},
		],
	},
	phy: {
		title: "Physics",
		questions: [
			{
				q: "Unit of electric field is:",
				options: ["N", "N/C", "C/N", "V"],
				answer: 1,
				explain: "Electric field E has SI unit newton per coulomb (N/C).",
			},
			{
				q: "Dimension of Planck’s constant h is:",
				options: ["MLT⁻²", "ML²T⁻²", "ML²T⁻¹", "M⁻¹L²T"],
				answer: 2,
				explain: "h has dimensions of action or angular momentum: ML²T⁻¹.",
			},
		],
	},
	chem: {
		title: "Chemistry",
		questions: [
			{
				q: "pH of a 1×10⁻³ M HCl solution is:",
				options: ["1", "2", "3", "11"],
				answer: 2,
				explain: "Strong acid: pH = −log[H⁺] = 3.",
			},
			{
				q: "Avogadro’s number is approximately:",
				options: ["6.02×10²²", "6.02×10²³", "6.02×10²⁴", "6.02×10²⁵"],
				answer: 1,
				explain: "NA ≈ 6.022×10²³ mol⁻¹.",
			},
		],
	},
	bio: {
		title: "Biology",
		questions: [
			{
				q: "Functional unit of kidney is:",
				options: ["Neuron", "Nephron", "Neuroglia", "Alveolus"],
				answer: 1,
				explain: "Each kidney contains ~1 million nephrons.",
			},
			{
				q: "Which organelle is the site of protein synthesis?",
				options: ["Mitochondria", "Golgi apparatus", "Ribosome", "Lysosome"],
				answer: 2,
				explain: "Ribosomes translate mRNA to polypeptides.",
			},
		],
	},
};

const els = {
	subjectBadge: document.getElementById("subjectBadge"),
	progressIndex: document.getElementById("progressIndex"),
	progressTotal: document.getElementById("progressTotal"),
	progressBar: document.getElementById("progressBar"),
	questionText: document.getElementById("questionText"),
	options: document.getElementById("options"),
	explanation: document.getElementById("explanation"),
	prevBtn: document.getElementById("prevBtn"),
	nextBtn: document.getElementById("nextBtn"),
	submitBtn: document.getElementById("submitBtn"),
	restartBtn: document.getElementById("restartBtn"),
	shuffleToggle: document.getElementById("shuffleToggle"),
	resultsCard: document.getElementById("results"),
	scoreText: document.getElementById("scoreText"),
	reviewList: document.getElementById("reviewList"),
	reviewBtn: document.getElementById("reviewBtn"),
	againBtn: document.getElementById("againBtn"),
};

function getActiveSubject() {
	return subjects[state.currentSubjectKey];
}

function generateOrder(length) {
	const order = Array.from({ length }, (_, i) => i);
	if (state.shuffled) {
		for (let i = order.length - 1; i > 0; i -= 1) {
			const j = Math.floor(Math.random() * (i + 1));
			[order[i], order[j]] = [order[j], order[i]];
		}
	}
	return order;
}

function resetQuiz() {
	const qlen = getActiveSubject().questions.length;
	state.currentIndex = 0;
	state.answers = Array(qlen).fill(null);
	state.order = generateOrder(qlen);
	els.progressTotal.textContent = String(qlen);
	updateUI();
}

function updateHeader() {
	const subject = getActiveSubject();
	els.subjectBadge.textContent = subject.title;
	const allPills = document.querySelectorAll('.nav-pill');
	allPills.forEach((btn) => {
		btn.classList.toggle('is-active', btn.dataset.subject === state.currentSubjectKey);
	});
}

function renderQuestion() {
	const subject = getActiveSubject();
	const qIndex = state.order[state.currentIndex];
	const q = subject.questions[qIndex];
	els.questionText.textContent = q.q;
	els.options.innerHTML = '';
	els.explanation.hidden = true;
	els.explanation.textContent = '';

	const letters = ['A','B','C','D','E','F'];
	q.options.forEach((text, idx) => {
		const id = `opt-${idx}`;
		const label = document.createElement('label');
		label.className = 'option';
		label.setAttribute('for', id);

		const input = document.createElement('input');
		input.type = 'radio';
		input.name = 'answer';
		input.id = id;
		input.value = String(idx);
		input.checked = state.answers[state.currentIndex] === idx;

		const letter = document.createElement('div');
		letter.className = 'letter';
		letter.textContent = letters[idx];

		const span = document.createElement('div');
		span.textContent = text;

		label.appendChild(letter);
		label.appendChild(span);
		label.appendChild(input);

		label.addEventListener('click', () => {
			state.answers[state.currentIndex] = idx;
			checkIfEndAndToggle();
		});

		els.options.appendChild(label);
	});
}

function renderProgress() {
	els.progressIndex.textContent = String(state.currentIndex + 1);
	const total = getActiveSubject().questions.length;
	const pct = Math.round(((state.currentIndex) / total) * 100);
	els.progressBar.style.width = `${pct}%`;
}

function checkIfEndAndToggle() {
	const total = getActiveSubject().questions.length;
	const allAnswered = state.answers.every((a) => a !== null);
	els.submitBtn.hidden = !allAnswered || state.currentIndex < total - 1;
	els.nextBtn.hidden = state.currentIndex >= total - 1;
}

function updateUI() {
	updateHeader();
	renderQuestion();
	renderProgress();
	els.prevBtn.disabled = state.currentIndex === 0;
	checkIfEndAndToggle();
}

function scoreQuiz() {
	const subject = getActiveSubject();
	let correct = 0;
	const details = [];
	state.order.forEach((qPointer, i) => {
		const q = subject.questions[qPointer];
		const chosen = state.answers[i];
		const isCorrect = chosen === q.answer;
		if (isCorrect) correct += 1;
		details.push({ q, chosen, isCorrect });
	});
	return { correct, total: subject.questions.length, details };
}

function showResults() {
	const { correct, total, details } = scoreQuiz();
	els.scoreText.textContent = `${correct} / ${total}`;
	els.reviewList.innerHTML = '';
	for (const item of details) {
		const div = document.createElement('div');
		div.className = 'review-item';
		const your = item.chosen != null ? String.fromCharCode(65 + item.chosen) : '—';
		const ans = String.fromCharCode(65 + item.q.answer);
		div.innerHTML = `<strong>${item.isCorrect ? 'Correct' : 'Wrong'}</strong> · ${item.q.q}<br/><small>Your: ${your} • Ans: ${ans}</small><br/><small>${item.q.explain || ''}</small>`;
		els.reviewList.appendChild(div);
	}
	document.querySelector('.quiz-card').hidden = true;
	els.resultsCard.hidden = false;
}

function attachNavHandlers() {
	document.querySelectorAll('.nav-pill').forEach((btn) => {
		btn.addEventListener('click', () => {
			state.currentSubjectKey = btn.dataset.subject;
			resetQuiz();
		});
	});

	els.prevBtn.addEventListener('click', () => {
		if (state.currentIndex > 0) {
			state.currentIndex -= 1;
			updateUI();
		}
	});
	els.nextBtn.addEventListener('click', () => {
		const total = getActiveSubject().questions.length;
		if (state.currentIndex < total - 1) {
			state.currentIndex += 1;
			updateUI();
		}
	});
	els.submitBtn.addEventListener('click', () => showResults());
	els.reviewBtn.addEventListener('click', () => {
		// back to quiz with explanations shown
		document.querySelector('.quiz-card').hidden = false;
		els.resultsCard.hidden = true;
		// Mark correct/wrong on current question
		const qIndex = state.order[state.currentIndex];
		const q = getActiveSubject().questions[qIndex];
		Array.from(els.options.children).forEach((opt, idx) => {
			opt.classList.remove('correct', 'wrong');
			if (idx === q.answer) opt.classList.add('correct');
			else if (state.answers[state.currentIndex] === idx) opt.classList.add('wrong');
		});
		els.explanation.hidden = false;
		els.explanation.textContent = q.explain || '';
	});
	els.againBtn.addEventListener('click', () => {
		els.resultsCard.hidden = true;
		document.querySelector('.quiz-card').hidden = false;
		resetQuiz();
	});

	els.restartBtn.addEventListener('click', resetQuiz);
	els.shuffleToggle.addEventListener('change', (e) => {
		state.shuffled = e.target.checked;
		resetQuiz();
	});

	document.getElementById('themeToggle').addEventListener('click', () => {
		document.body.classList.toggle('theme-light');
		document.body.classList.toggle('theme-dark');
		saveTheme();
	});
}

function saveTheme() {
	try {
		localStorage.setItem('me_theme', document.body.classList.contains('theme-dark') ? 'dark' : 'light');
	} catch {}
}

function loadTheme() {
	let pref = 'dark';
	try { pref = localStorage.getItem('me_theme') || pref; } catch {}
	const prefersLight = window.matchMedia && window.matchMedia('(prefers-color-scheme: light)').matches;
	if (pref === 'light' || (prefersLight && !localStorage.getItem('me_theme'))) {
		document.body.classList.add('theme-light');
	} else {
		document.body.classList.add('theme-dark');
	}
}

function init() {
	loadTheme();
	attachNavHandlers();
	resetQuiz();
}

document.addEventListener('DOMContentLoaded', init);

