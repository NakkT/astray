// Astray website. Change the price or the colors here and the whole page follows.
// Each color needs two pictures in img/: bike-ID.webp and on-ID.webp.
const PRICE = 159;
// The sign-up box's Web3Forms access key. It's meant to be public: all it can do is send mail to its owner.
// While it's empty, the box and its button stay hidden.
const SIGNUP_KEY = '';
const COLORS = [
  { id: 'black', name: 'Black', hex: '#1c1d1f' },
  { id: 'dark_gray', name: 'Dark gray', hex: '#55595e' },
  { id: 'light_gray', name: 'Light gray', hex: '#b4b7b9' },
  { id: 'white', name: 'White', hex: '#efefec' },
  { id: 'blue', name: 'Blue', hex: '#1f4e9e' },
  { id: 'sky_blue', name: 'Sky blue', hex: '#6fa8cf' },
  { id: 'green', name: 'Green', hex: '#1f6b3f' },
  { id: 'olive', name: 'Olive', hex: '#5f6340' },
  { id: 'red', name: 'Red', hex: '#b5262b' },
  { id: 'orange', name: 'Orange', hex: '#e8692a' }
];

$(function () {
  const picked = { bike: 'blue', astray: 'red' };
  const find = id => COLORS.find(c => c.id === id);
  $('.price').text('$' + PRICE);

  // --- Color picker. It remembers the visitor's last choice in their own browser.
  try {
    const saved = JSON.parse(localStorage.getItem('astray-colors')) || {};
    for (const key in picked) if (find(saved[key])) picked[key] = saved[key];
  } catch (e) { /* storage can be blocked; the defaults still work */ }

  $('#bike, #astray').each(function () {
    const group = this.id;
    $(this).find('.dots').append(COLORS.map(c =>
      $('<label>').attr('title', c.name).append(
        $('<input type="radio">').attr({ name: group, id: group + '-' + c.id, value: c.id, 'aria-label': c.name }),
        $('<span>').css('background', c.hex)
      )));
  });

  // Load the new picture first, then swap it in, so the bike never blinks.
  function swap(img, src) {
    const $img = $(img);
    $img.data('want', src);
    if ($img.attr('src') === src) return;
    const next = new Image();
    next.onload = () => { if ($img.data('want') === src) $img.attr('src', src); };
    next.src = src;
  }
  function show() {
    const bike = find(picked.bike), astray = find(picked.astray), same = bike === astray;
    $('#bike-' + bike.id + ', #astray-' + astray.id).prop('checked', true);
    $('#bike legend b').text(bike.name);
    $('#astray legend b').text(astray.name);
    swap('#bikePic', 'img/bike-' + bike.id + '.webp');
    swap('#astrayPic', 'img/on-' + astray.id + '.webp');
    $('#verdict').text(same
      ? 'Matched. Astray is under the bottle, in ' + astray.name.toLowerCase() + '.'
      : astray.name + ' Astray on a ' + bike.name.toLowerCase() + ' bike. Match them to hide it.');
    $('#match').toggle(!same);
  }
  function save() {
    try { localStorage.setItem('astray-colors', JSON.stringify(picked)); } catch (e) { /* not saved */ }
  }
  $('.dots').on('change', 'input', function () { picked[this.name] = this.value; show(); save(); });
  $('#match').on('click', function () {
    picked.astray = picked.bike; show(); save();
    $('#astray-' + picked.astray).trigger('focus');
  });
  show();

  // --- What's inside: the numbered dots and the list open the same part.
  function openPart(id) {
    $('[data-part]').each(function () {
      const on = this.dataset.part === id;
      $(this).toggleClass('on', on);
      if ($(this).is('.plist button')) $(this).attr('aria-expanded', on);
    });
    $('.more').each(function () { $(this).toggle(this.id === 'more-' + id); });
  }
  $('[data-part]').on('click', function () { openPart(this.dataset.part); });
  openPart('gps');

  // --- The story: the phone shows the screen that belongs to the open step.
  function openStep(name) {
    $('.scr').each(function () { $(this).toggleClass('on', this.dataset.s === name); });
    $('[data-step]').each(function () { $(this).toggleClass('on', this.dataset.step === name); });
    $('button[data-step]').each(function () { $(this).attr('aria-pressed', this.dataset.step === name); });
  }
  $('button[data-step]').on('click', function () { openStep(this.dataset.step); });
  openStep($('[data-step]').first().data('step'));
  const hours = $('li[data-step]').get();
  if (hours.length) {
    const nearest = () => {
      const line = innerHeight * (innerWidth > 820 ? 0.5 : 0.72);
      let best = hours[0];
      for (const h of hours) if (h.getBoundingClientRect().top < line) best = h;
      openStep(best.dataset.step);
    };
    addEventListener('scroll', nearest, { passive: true });
    addEventListener('resize', nearest);
    nearest();
  }

  // --- Will it fit? Astray is 21.7 cm long.
  function fits() {
    const cm = +$('#tube').val(), bolts = $('#hasBolts').prop('checked');
    $('#tubeOut').text(cm + ' cm (' + (cm / 2.54).toFixed(1) + ' in)');
    const no = cm < 22, tight = cm < 24;
    $('#fitAnswer').toggleClass('no', no).text(no
      ? 'Too short. Astray needs about 22 cm of clear tube.'
      : (tight ? 'Just enough room. ' : 'It should fit. ') + (bolts ? 'Bolt it on under the bottle holder.' : 'Use the strap plate.'));
  }
  $('#tube, #hasBolts').on('input change', fits);
  $('#checker').on('submit', e => e.preventDefault());
  fits();

  // --- The film: phones get the square version. It plays only while it's on screen.
  const video = $('#filmVideo')[0], $button = $('#filmButton');
  const file = 'video/astray-' + (matchMedia('(max-width: 640px)').matches ? 'square' : 'wide');
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches || (navigator.connection && navigator.connection.saveData);
  let wanted = !calm;
  video.poster = file + '.webp';
  const play = () => {
    if (!video.src) video.src = file + '.mp4';
    video.play().catch(() => {});
  };
  $(video).on('play pause', () => $button.text(video.paused ? 'Play' : 'Pause'));
  $button.on('click', () => { wanted = video.paused; if (wanted) play(); else video.pause(); });
  new IntersectionObserver(seen => {
    if (seen[seen.length - 1].isIntersecting && wanted) play(); else video.pause();
  }, { threshold: 0.25 }).observe(video);

  // The sign-up box. It says "you're on the list" only when the service confirms it got the email.
  if (SIGNUP_KEY) $('#signup, .want').prop('hidden', false);
  const $send = $('#signupForm button'), $result = $('#signupResult');
  let leaving = false;
  $('#signupMode').on('click', function () {
    leaving = !leaving;
    $send.text(leaving ? 'Take me off the list' : "Tell me when it's ready");
    $('#signupForm label').text(leaving ? 'Email to take off the list' : 'Your email');
    $(this).text(leaving ? 'Go back to signing up' : 'Take me off the list');
    $result.text('');
    $('#signupEmail').trigger('focus');
  });
  $('#signupForm').on('submit', function (e) {
    e.preventDefault();
    const off = leaving;
    $send.add('#signupMode').prop('disabled', true);
    $result.text('Sending...');
    $.ajax({
      url: 'https://api.web3forms.com/submit', method: 'POST', timeout: 20000,
      contentType: 'application/json', dataType: 'json',
      data: JSON.stringify({
        access_key: SIGNUP_KEY,
        from_name: 'Astray website',
        subject: off ? 'Astray: take this person off the list' : 'Astray: someone wants one at $' + PRICE,
        email: $('#signupEmail').val().trim()
      })
    }).then(answer => {
      if (!answer || !answer.success) throw new Error('refused');
      $('#signupEmail').val('');
      $result.text(off ? "Got it. You'll be taken off the list." : "You're on the list. Thank you!");
    }).catch(() => $result.text("That didn't go through. Please try again later."))
      .always(() => $send.add('#signupMode').prop('disabled', false));
  });
});
