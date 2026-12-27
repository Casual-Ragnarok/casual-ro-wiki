// Each GRF directory shares one case-insensitive namespace across all forms.
module.exports=forms=>{
 const names=new Set(),resources=new Map()
 for(const {id,resource} of forms){
  if(!resource||!/^[a-z0-9][a-z0-9._-]*$/i.test(resource)||names.has(resource.toLowerCase())||resources.has(id)){
   throw Error('Invalid or duplicate egg resource: '+id+' '+resource)
  }
  names.add(resource.toLowerCase())
  resources.set(id,resource)
 }
 return resources
}
