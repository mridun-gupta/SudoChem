function assert_close(m, e, tol, type, label)
%TF.ASSERT_CLOSE  rel: |m-e| <= tol |e|; abs: |m-e| <= tol (element-wise).
if nargin < 5, label = ''; end
switch type
    case 'rel', ok = abs(m - e) <= tol * abs(e);
    otherwise,  ok = abs(m - e) <= tol;
end
if ~all(ok(:))
    k = find(~ok, 1);
    error('ENERGY025:tf:notClose', '%s: model %.12g vs expected %.12g (%s tol %g)', label, m(k), e(k), type, tol);
end
end
