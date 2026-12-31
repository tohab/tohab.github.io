export default {
  extends: ["stylelint-config-recommended-scss"],
  ignoreFiles: ["**/*.min.css", "_sass/font-awesome/**", "etc/tutor/assets/**"],
  rules: {
    // Fires on nearly every nested component here, and never on a real bug.
    "no-descending-specificity": null,
    // Dark-theme rules sit beside the component they restyle, so their selector repeats.
    "no-duplicate-selectors": null,
  },
};
