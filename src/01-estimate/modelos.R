# Ported from the author's earlier analysis (functions unchanged). Dropped: the quarterly consumption-panel helper, not in scope.
lag_k <- function(x,k=1L) c(rep(NA_real_,min(k,length(x))),if(k<length(x)) head(x,-k) else numeric())
month_index <- function(x) as.integer(substr(x,1,4))*12L+as.integer(substr(x,6,7))-1L
as_month <- function(x) sprintf('%04d-%02d-01',x%/%12L,x%%12L+1L)
growth_log <- function(x,k=12L) {x[x<=0]<-NA_real_;100*(log(x)-log(lag_k(x,k)))}
ols_hac <- function(y,x,index,bandwidth=3L) {
  x<-as.matrix(x);ok<-is.finite(y)&apply(x,1,function(v)all(is.finite(v)))
  n_in<-length(y);y<-y[ok];x<-x[ok,,drop=FALSE];index<-index[ok]
  if(length(y)<max(12L,ncol(x)+3L))return(list(status='muestra_insuficiente',n=length(y),n_input=n_in))
  fit<-lm.fit(x,y)
  if(fit$rank<ncol(x))return(list(status='rango_deficiente',n=length(y),n_input=n_in))
  score<-x*as.numeric(fit$residuals);meat<-crossprod(score)
  if(bandwidth>0)for(k in seq_len(bandwidth)) {
    j<-match(index-k,index);keep<-!is.na(j)
    cross<-crossprod(score[keep,,drop=FALSE],score[j[keep],,drop=FALSE])
    meat<-meat+(1-k/(bandwidth+1))*(cross+t(cross))
  }
  bread<-solve(crossprod(x));cov<-bread%*%meat%*%bread*length(y)/(length(y)-ncol(x))
  se<-sqrt(pmax(0,diag(cov)));q<-qt(.975,df=length(y)-ncol(x))
  list(status='estimado',n=length(y),n_input=n_in,coef=fit$coefficients,se=se,cov=cov,
    lower=fit$coefficients-q*se,upper=fit$coefficients+q*se,rmse=sqrt(mean(fit$residuals^2)),
    ac1=if(sd(fit$residuals)>0)cor(head(fit$residuals,-1),tail(fit$residuals,-1))else NA_real_,condition=kappa(x))
}
forecast_ar <- function(d,external,min_train=60L,window=Inf,start='2015-01-01') {
  x<-cbind(intercepto=1,ar=d$ar,as.matrix(d[,external,drop=FALSE]))
  complete<-is.finite(d$y)&apply(x,1,function(z)all(is.finite(z)))
  out<-list()
  for(i in which(d$fecha>=start)) {
    train<-which(seq_len(nrow(d))<i & complete)
    if(is.finite(window)) train<-train[train>=i-window]
    fit<-ols_hac(d$y[train],x[train,,drop=FALSE],d$indice[train],0)
    ar<-ols_hac(d$y[train],x[train,1:2,drop=FALSE],d$indice[train],0)
    ok<-fit$status=='estimado'&&fit$n>=min_train&&all(is.finite(x[i,]))
    out[[length(out)+1L]]<-data.frame(fecha=d$fecha[i],observado=d$y[i],sin_crecimiento=0,persistencia=d$ar[i],
      ar=if(ok&&ar$status=='estimado')sum(x[i,1:2]*ar$coef)else NA_real_,
      completo=if(ok)sum(x[i,]*fit$coef)else NA_real_,
      componente_externo=if(ok)sum(x[i,-(1:2)]*fit$coef[-(1:2)])else NA_real_,
      n_train=length(train),max_label=if(length(train))max(d$fecha[train])else NA_character_,
      max_predictor=if(i>1L)d$fecha[i-1L]else NA_character_,
      estado=if(ok)'estimado_retrospectivo'else'muestra_o_predictor_insuficiente')
  }
  do.call(rbind,out)
}
fixed_weights <- function(d,components,end='2008-12-01') {
  z<-d[d$fecha>='2008-01-01' & d$fecha<=end,]
  expected<-month_index(end)-month_index('2008-01-01')+1L
  if(nrow(z)!=expected||any(!is.finite(as.matrix(z[,c(components,'total')]))))stop('Base de pesos incompleta')
  colSums(z[,components,drop=FALSE])/sum(z$total)
}
