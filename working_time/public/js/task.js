// Copyright (c) 2026, ALYF GmbH and contributors
// For license information, please see license.txt

const GITHUB_STATES = {
	open: { label: __("Open"), color: "green" },
	merged: { label: __("Merged"), color: "purple" },
	closed: { label: __("Closed"), color: "gray" },
};

frappe.ui.form.on("Task", {
	refresh(frm) {
		const field = frm.get_field("github_links");
		field.html("");
		if (frm.is_new()) {
			return;
		}

		frappe
			.xcall("working_time.task.get_github_links", { task: frm.doc.name })
			.then((links) => field.html(get_github_links_html(links)));
	},
});

function get_github_links_html(links) {
	if (!links.length) {
		return "";
	}

	const items = links
		.map((link) => {
			const url = encodeURI(link.url);
			const title = frappe.utils.escape_html(link.title);
			const state = GITHUB_STATES[link.state];
			return `<li>
			<a href="${url}" target="_blank" rel="noopener noreferrer">${title}</a>
			<span class="indicator-pill ${state.color}">${state.label}</span>
		</li>`;
		})
		.join("");
	const label = __("GitHub");
	return `<label class="control-label">${label}</label><ul class="list-unstyled">${items}</ul>`;
}
