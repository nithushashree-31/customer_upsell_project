function updateFileName(){
  const input = document.getElementById('fileInput');
  const span = document.getElementById('fileName');
  if(input && span){
    if(input.files.length){ span.textContent = input.files[0].name; }
    else { span.textContent = "No file chosen"; }
  }
}
