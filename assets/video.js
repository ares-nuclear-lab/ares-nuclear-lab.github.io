// Load the original Penn State video only when a visitor chooses to play it.
const videoPlay = document.querySelector("#penn-state-video-play");
if (videoPlay) {
  videoPlay.addEventListener("click", (event) => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    const video = document.createElement("iframe");
    video.src = "https://www.youtube.com/embed/rFq0yyH6Y4I?rel=0&autoplay=1";
    video.title = "Nuclear Engineering at Penn State";
    video.allow = "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share";
    video.referrerPolicy = "strict-origin-when-cross-origin";
    video.allowFullscreen = true;
    document.querySelector("#penn-state-video-stage").replaceChildren(video);
    video.focus();
  });
}
