const copyUrlButton = document.getElementById("copy-url-button");

if (copyUrlButton && copyUrlButton.textContent.trim() === "Copy URL") {
  copyUrlButton.addEventListener("click", async () => {
    await navigator.clipboard.writeText(copyUrlButton.dataset.fullVisitUrl);
    copyUrlButton.textContent = "Copied!";
  });
}
