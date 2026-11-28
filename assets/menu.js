// Closes the mobile menu when a link in it is tapped. The menu works without this script.
document.querySelectorAll("details.menu a").forEach(function (link) {
  link.addEventListener("click", function () {
    var menu = link.closest("details.menu");
    if (menu) menu.removeAttribute("open");
  });
});
