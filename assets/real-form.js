/* The real valuation form (#real on the home page). Netlify Forms takes one file per field and refuses a post over
   8 MB, and two phone photos can pass that, so each photo is made smaller in the browser before it is sent.
   If anything here fails, the form still posts the original file. */
(function(){
  var MAX = 1800;
  function shrink(input){
    var f = input.files && input.files[0];
    if(!f || !/^image\//.test(f.type) || f.size < 900000 || !window.DataTransfer || !window.createImageBitmap) return Promise.resolve();
    return createImageBitmap(f, {imageOrientation:'from-image'}).then(function(b){
      var k = Math.min(1, MAX / Math.max(b.width, b.height));
      var c = document.createElement('canvas');
      c.width = Math.round(b.width * k); c.height = Math.round(b.height * k);
      var g = c.getContext('2d');
      g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height);
      g.drawImage(b, 0, 0, c.width, c.height);
      return new Promise(function(ok){ c.toBlob(ok, 'image/jpeg', .85); });
    }).then(function(blob){
      if(!blob || blob.size >= f.size) return;
      var d = new DataTransfer();
      d.items.add(new File([blob], f.name.replace(/\.\w+$/, '') + '.jpg', {type:'image/jpeg'}));
      input.files = d.files;
    }).catch(function(){});
  }
  var form = document.querySelector('form[name="valuation"]');
  if(!form) return;
  form.addEventListener('submit', function(e){
    if(form.dataset.ready) return;
    e.preventDefault();
    var b = form.querySelector('button[type="submit"]'); b.disabled = true;
    Promise.all([].map.call(form.querySelectorAll('input[type="file"]'), shrink)).then(function(){
      form.dataset.ready = '1'; form.submit();
    });
  });
  /* back button: let the form be sent again */
  window.addEventListener('pageshow', function(){ delete form.dataset.ready; form.querySelector('button[type="submit"]').disabled = false; });
})();
