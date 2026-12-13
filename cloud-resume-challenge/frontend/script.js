"use strict";

// Keep the footer year current without requiring a backend service.
const yearElement = document.getElementById("current-year");

if (yearElement) {
  yearElement.textContent = String(new Date().getFullYear());
}

// The endpoint remains empty until the API has been deployed and verified.
const visitorCountElement = document.getElementById("visitor-count");
const apiUrlElement = document.querySelector('meta[name="visitor-api-url"]');
const visitorApiUrl = apiUrlElement ? apiUrlElement.content.trim() : "";

if (visitorCountElement && visitorApiUrl) {
  fetch(visitorApiUrl, {
    method: "GET",
    headers: { Accept: "application/json" },
  })
    .then((response) => {
      if (!response.ok) {
        throw new Error("Visitor API returned HTTP " + response.status);
      }
      return response.json();
    })
    .then((data) => {
      if (!Number.isSafeInteger(data.count) || data.count < 0) {
        throw new Error("Visitor API returned an invalid count.");
      }
      visitorCountElement.textContent = data.count.toLocaleString();
    })
    .catch(() => {
      visitorCountElement.textContent = "Temporarily unavailable";
    });
}
