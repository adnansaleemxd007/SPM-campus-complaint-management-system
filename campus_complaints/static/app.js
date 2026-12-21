// Apply the admin filters as soon as a dropdown value is chosen.
document.querySelectorAll(".filters select").forEach(function (select) {
  select.addEventListener("change", function () {
    select.form.submit();
  });
});
